"""Project-owned Podman publication."""
import argparse
import fcntl
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile

BMFORGE_COMPONENT = {"id": "bmforge.containerization", "spec_version": "0.9.0"}
ROOT = Path(__file__).resolve().parent.parent
REGISTRY = "registry.lab.osoyalce.com"
RUNBOOK = "docs/container.md"
CERTS = Path.home() / ".config/containers/certs.d" / REGISTRY
RECEIPTS = Path.home() / ".local/state/bmconhub/publications"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def unique(pairs):
    result = dict(pairs)
    require(len(result) == len(pairs), "Duplicate manifest field")
    return result


def recipe(root):
    cfg = json.loads((root / "container.json").read_text(), object_pairs_hook=unique)
    require(set(cfg) == {"project", "repository", "platform", "test", "smoke"},
            "Use the documented container.json keys")
    require(re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9-]*/[A-Za-z0-9][A-Za-z0-9_.-]*", cfg["project"]),
            "Expected a GitHub owner/project")
    require(re.fullmatch(r"[a-z][a-z0-9]*(?:-[a-z0-9]+)*", cfg["repository"]),
            "Expected a lowercase image repository")
    require(cfg["platform"] in ("linux/amd64", "linux/arm64"), "Unsupported target platform")
    for key in ("test", "smoke"):
        require(isinstance(cfg[key], list) and cfg[key] and
                all(isinstance(x, str) and x for x in cfg[key]), f"Invalid {key} argument list")
    return cfg


def run(*args, cwd=None, capture=False, timeout=120, umask=-1):
    result = subprocess.run(args, cwd=cwd, text=True, check=True, timeout=timeout, umask=umask,
                            stdout=subprocess.PIPE if capture else None)
    return result.stdout.strip() if capture else None


def checkout(project, tag, src):
    # Only Git creates the image payload. Its parent directory stays private.
    run("git", "clone", "--depth", "1", "--branch", tag, "--",
        f"https://github.com/{project}.git", src, umask=0o022)
    commit = run("git", "rev-parse", "--verify", f"refs/tags/{tag}^{{commit}}", cwd=src, capture=True)
    require(run("git", "rev-parse", "HEAD", cwd=src, capture=True) == commit and
            not run("git", "status", "--porcelain", cwd=src, capture=True),
            "Checkout must be clean and match the release tag")
    for name in (RUNBOOK, "Containerfile", "container.json"):
        path = src / name
        require(path.is_file() and path.resolve() == path, f"Missing regular release file {name}")
    return commit


def registry_status(repo, tag):
    return run("curl", "-q", "-sS", "--max-time", "30", "--cacert", CERTS / "ca.crt",
               "--cert", CERTS / "client.cert", "--key", CERTS / "client.key",
               "-H", "Accept: application/vnd.oci.image.manifest.v1+json, "
               "application/vnd.oci.image.index.v1+json, application/vnd.docker.distribution."
               "manifest.v2+json, application/vnd.docker.distribution.manifest.list.v2+json",
               "-I", "-o", "/dev/null", "-w", "%{http_code}",
               f"https://{REGISTRY}/v2/{repo}/manifests/{tag}", capture=True)


def publish(local, tag, recorder):
    require(re.fullmatch(r"[A-Za-z0-9_][A-Za-z0-9_.-]{0,127}", tag), "Invalid release tag")
    require(recorder and Path(recorder).is_absolute() and Path(recorder).is_file()
            and os.access(recorder, os.X_OK),
            "Set BMCONHUB_RECORDER to the absolute path of the executable record-publication")
    project, repo = local["project"], local["repository"]
    image = f"{REGISTRY}/{repo}:{tag}"
    receipt = RECEIPTS / repo / tag
    receipt.mkdir(mode=0o700, parents=True, exist_ok=True)
    with (receipt / "publish.lock").open("a") as lock, tempfile.TemporaryDirectory() as work:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        src = Path(work) / "src"
        commit = checkout(project, tag, src)
        cfg = recipe(src)
        require((project, repo) == (cfg["project"], cfg["repository"]),
                "Release project or repository differs from local publication target")
        epoch = run("git", "show", "-s", "--format=%ct", commit, cwd=src, capture=True)
        inputs = f"{project}\n{commit}\n{cfg['platform']}\n{epoch}\n"
        saved, digest_file = receipt / "build-inputs", receipt / "digest"
        if saved.exists():
            require(saved.read_text() == inputs, "Release conflicts with saved build inputs")
        status = registry_status(repo, tag)
        if status == "404":
            require(not digest_file.exists(), "Registry tag missing despite an existing push receipt")
            # Keep test-generated files out of the image and the recorder's checkout.
            tests = Path(work) / "tests"
            shutil.copytree(src, tests, symlinks=True)
            run(*cfg["test"], cwd=tests, timeout=1800)
            iid = Path(work) / "image-id"
            run("podman", "build", "--iidfile", iid, "--format", "oci", "--platform", cfg["platform"],
                "--timestamp", epoch, "--label", f"org.opencontainers.image.source=https://github.com/{project}",
                "--label", f"org.opencontainers.image.version={tag}", "--label",
                f"org.opencontainers.image.revision={commit}", "-t", image, ".", cwd=src, timeout=1800)
            built = iid.read_text().strip()
            require(re.fullmatch(r"(sha256:)?[0-9a-f]{64}", built), "Invalid image ID")
            run("podman", "run", "--rm", "--read-only", "--network", "none", built, *cfg["smoke"])
            saved.write_text(inputs)
            (receipt / "podman-version.txt").write_text(run("podman", "version", capture=True) + "\n")
            require(registry_status(repo, tag) == "404", "Registry tag changed during build")
            run("podman", "push", "--cert-dir", CERTS, "--digestfile", digest_file,
                built, f"docker://{image}", timeout=1800)
        else:
            require(status == "200", f"Registry lookup failed with HTTP {status}")
            require(saved.is_file() and digest_file.is_file(),
                    "Existing tag has no matching receipt. Reconcile before retrying")
        digest = digest_file.read_text().strip()
        require(re.fullmatch(r"sha256:[0-9a-f]{64}", digest), "Invalid push receipt")
        reference = f"{REGISTRY}/{repo}@{digest}"
        run("podman", "pull", "--cert-dir", CERTS, reference, timeout=900)
        # The BMConHub CLI checks the live tag digest before writing provenance.
        run(recorder, "--checkout", src, "--repository", repo, "--tag", tag,
            "--digest", digest, "--github-project", project, "--runbook", RUNBOOK)
        print(reference)


def main():
    parser = argparse.ArgumentParser()
    actions = parser.add_subparsers(dest="action", required=True)
    publisher = actions.add_parser("publish", help="Build and publish an existing GitHub release")
    publisher.add_argument("tag")
    args = parser.parse_args()
    os.umask(0o077)
    cfg = recipe(ROOT)
    publish(cfg, args.tag, os.getenv("BMCONHUB_RECORDER"))


if __name__ == "__main__":
    try:
        main()
    except (KeyError, OSError, TypeError, ValueError, subprocess.SubprocessError) as error:
        sys.exit(f"Container operation failed: {error}")
