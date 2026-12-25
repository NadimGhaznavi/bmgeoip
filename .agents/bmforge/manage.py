#!/usr/bin/env python3
"""Install and manage pinned BMForge Codex skills in Git repositories.

check-entry, check and verify report evidence without installing or updating skills.
"""

from argparse import ArgumentParser
from contextlib import contextmanager
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile


SOURCE_URL = "https://github.com/NadimGhaznavi/bmforge.git"
SOURCE_BRANCH = "main"
SKILLS = {
    "bmforge-project": (None, ()),
    "bmforge-constants": ("pages/component-constants.md", (
        "components/reference/snake-lab/snakelab/constants/DGame.py",
        "components/reference/snake-lab/snakelab/constants/DSQL.py",
        "components/reference/snake-lab/snakelab/constants/DMyLog.py",
        "components/reference/snake-lab/snakelab/constants/DSnakeLab.py",
        "components/reference/bmgeoip/bmgeoip/constants/DBMGeoIP.py",
        "components/reference/bmgeoip/bmgeoip/constants/DGeoIp.py",
        "components/reference/bmgeoip/bmgeoip/constants/DZMQ.py",
    )),
    "bmforge-localization": ("pages/component-localization.md", (
        "components/reference/minimal-mistakes/_includes/language-selector.html",
        "components/reference/minimal-mistakes/assets/js/multilingual.js",
        "components/reference/blog/_data/taxonomy_translations.yml",
        "components/reference/blog/es/index.md",
    )),
    "bmforge-installation": ("pages/component-installation.md", (
        "components/reference/devlog/scripts/deploy.py",
        "components/reference/devlog/scripts/install.sh",
        "components/reference/devlog/scripts/install-server.sh",
        "components/reference/devlog/scripts/upgrade.sh",
        "components/reference/devlog/tests/test_deployment.py",
        "components/reference/devlog/docs/architecture.md",
    )),
    "bmforge-credentials": ("pages/component-credentials.md", ()),
    "bmforge-up-docs": ("pages/component-up-docs.md", ()),
    "bmforge-checkpoint": ("pages/component-checkpoint.md", ()),
    "bmforge-testing": ("pages/component-testing.md", ()),
    "bmforge-dl": ("pages/component-dl.md", ()),
    "bmforge-http": ("pages/component-http.md", (
        "components/reference/bmgeoip/bmgeoip/server/BMGeoIPServer.py",
        "components/reference/bmgeoip/bmgeoip/server/BMGeoIPHandler.py",
        "components/reference/bmgeoip/bmgeoip/server/LookupHandler.py",
        "components/reference/bmdynip/bmdynip/server/static/index.html",
        "components/reference/bmdynip/bmdynip/server/static/style.css",
    )),
    "bmforge-zmq": ("pages/component-zmq-contract.md", (
        "components/reference/bmgeoip/bmgeoip/zmq/ZMQServer.py",
        "components/reference/bmgeoip/bmgeoip/zmq/ZMQMsg.py",
    )),
    "bmforge-db-server": ("pages/component-db-server.md", (
        "components/reference/bmgeoip/bmgeoip/interface/GeoIpDb.py",
        "components/reference/mycount/mycount/interface/VisitDb.py",
    )),
    "bmforge-git": ("pages/component-git.md", (
        "components/reference/snake-web-code/snakewebcode/interface/GitPublisher.py",
    )),
    "bmforge-visualization": ("pages/component-visualization.md", (
        "components/reference/mycount/mycount/server/ControlPages.py",
        "components/reference/mycount/mycount/server/templates/base.html",
        "components/reference/mycount/mycount/server/templates/chart_theme.html",
        "components/reference/mycount/mycount/server/templates/all_traffic.html",
        "components/reference/mycount/mycount/server/templates/pie_charts.html",
        "components/reference/mycount/mycount/server/templates/marketing_chart.html",
        "components/reference/mycount/mycount/server/templates/visitor_map.html",
        "components/reference/cmdb/cmdb/server/templates/home.html",
        "components/reference/cmdb/cmdb/server/static/machines.js",
        "components/reference/cmdb/cmdb/server/static/vendor/cytoscape-3.34.3.min.js",
        "components/reference/cmdb/cmdb/server/static/vendor/cytoscape-LICENSE",
    )),
    "bmforge-gif-animation": ("pages/component-gif-animation.md", (
        "components/reference/snake-web-code/snakewebcode/activity/SimulationAnimation.py",
    )),
    "bmforge-timeline": ("pages/component-timeline.md", ()),
    "bmforge-bmcyber": ("pages/component-bmcyber.md", ()),
    "bmforge-haproxy": ("pages/component-haproxy.md", ()),
    "bmforge-keepalived": ("pages/component-keepalived.md", ()),
    "bmforge-nftables": ("pages/component-nftables.md", ()),
    "bmforge-fail2ban": ("pages/component-fail2ban.md", ()),
    "bmforge-security-events": ("pages/component-security-events.md", ()),
    "bmforge-containerization": ("pages/component-containerization.md", ()),
    "bmforge-graphics": ("pages/component-graphics.md", ()),
    "bmforge-github-pages": ("pages/jekyll-setup.md", ()),
    "bmforge-rca": (None, ()),
}
BASE_SKILLS = ("bmforge-project", "bmforge-constants", "bmforge-localization", "bmforge-installation",
               "bmforge-credentials", "bmforge-up-docs", "bmforge-checkpoint")
REQUIRES = {
    "bmforge-timeline": ("bmforge-http",),
    "bmforge-fail2ban": ("bmforge-zmq",),
}
USDP_FILES = {
    "references/" + path: "skills/bmforge/references/" + path for path in (
        "usdp.md", "usdp/evolution.md", "usdp/requirements.md", "usdp/analysis.md",
        "usdp/design.md", "usdp/implementation.md", "usdp/deployment.md",
        "usdp/testing.md", "usdp/workflows.svg", "usdp/traces.svg",
    )
}
COMMON = (
    "pages/engineering-contract.md",
    "pages/classification.md",
    "pages/specification-lifecycle.md",
    "pages/component-blueprints.md",
)
HEALTH = "pages/health-checks.md"
DB_TEMPLATE = "components/templates/db-server/interface/DbMgr.py"
GIT_TEMPLATE = "components/templates/git/Git.py"
GIF_TEMPLATE = "components/templates/gif-animation/interface/GIFAnimation.py"
SECURITY_EVENTS_TEMPLATE = "components/templates/security-events/interface/SecurityEvents.py"
CONSTANTS_TEMPLATE = "templates/project/constants/DProject.py"
LOCALIZER_TEMPLATE = "components/templates/localization/interface/Localizer.py"
TEXT_TEMPLATE = "components/templates/constants/DText.py"
EN_CATALOG = "components/templates/localization/locales/en.json"
RELEASE_TEMPLATES = {
    "requirements.txt": "templates/project/requirements.txt",
    "scripts/new-release.sh": "templates/project/scripts/new-release.sh",
    "scripts/check-cmdb.py": "templates/project/scripts/check-cmdb.py",
    "CHANGELOG.md": "templates/project/CHANGELOG.md",
}
NATIVE_SCRIPTS = ("scripts/install.py", "scripts/install.sh", "scripts/upgrade.sh", "scripts/uninstall.sh")
RELEASE_GUIDES = ("pages/release-setup.md", "pages/creating-a-release.md",
                  "pages/changelog-maintenance.md")
INSTALLATION_GUIDES = ("pages/installation-scripts.md", "pages/cmdb-compliance.md")
GITHUB_PAGES_ASSETS = {
    "_config.yml": "templates/_config.yml",
    "jekyll-gh-pages.yml": "templates/jekyll-gh-pages.yml",
    "index.md": "templates/github-pages/index.md",
    "README.md": "templates/github-pages/README.md",
    "page.md": "templates/github-pages/page.md",
}
GITHUB_PAGES_GUIDES = ("pages/github-pages-publishing.md",
                      "pages/multilingual-documentation.md")
CREDENTIAL_FILES = {
    "assets/" + path: "components/templates/credentials/" + path for path in (
        "credentials.json", "scripts/credentials.py", "scripts/credentials.sh",
    )
}
CONTAINER_FILES = {
    "assets/" + path: "components/templates/containerization/" + path for path in (
        "container.json", "docs/container.md", "scripts/container_tool.py",
        "scripts/publish-container.sh",
    )
}
CONTAINER_FILES["agents/openai.yaml"] = "skills/bmforge-containerization/agents/openai.yaml"
GRAPHICS_FILES = {
    path: "skills/bmforge-graphics/" + path for path in (
        "agents/openai.yaml",
        "scripts/compose.py",
        "references/visual-identity.md",
        "references/diagram-conventions.md",
        "examples/llamasrv-architecture.webp",
        "assets/bear-and-moose/background.png",
        "assets/bear-and-moose/header.svg",
        "assets/bear-and-moose/palette.json",
        "assets/bear-and-moose/icons/symbols.svg",
        "assets/bear-and-moose/templates/architecture.svg",
        "assets/bear-and-moose/templates/data-flow.svg",
        "assets/bear-and-moose/templates/activity.svg",
        "assets/bear-and-moose/templates/sequence.svg",
    )
}
GRAPHICS_FILES.update({
    "examples/system-architecture.svg": "pages/images/graphics-architecture.svg",
    "examples/data-flow.svg": "pages/images/graphics-data-flow.svg",
})
UP_FILES = {
    path: "skills/bmforge-up-docs/" + path for path in (
        "agents/openai.yaml", "assets/README.md", "assets/scenario.md", "references/example.md",
    )
}
# Installed path -> repository source. Keep each project pin usable on its own.
SKILL_FILES = {
    "bmforge-project": {"assets/release/" + dest: path for dest, path in RELEASE_TEMPLATES.items()},
    "bmforge-constants": {"assets/DProject.py": CONSTANTS_TEMPLATE},
    "bmforge-localization": {
        "assets/Localizer.py": LOCALIZER_TEMPLATE,
        "assets/DText.py": TEXT_TEMPLATE,
        "assets/en.json": EN_CATALOG,
    },
    "bmforge-installation": {
        "assets/" + dest: "templates/project/" + dest
        for dest in ("requirements.txt", "scripts/check-cmdb.py", *NATIVE_SCRIPTS)
    },
    "bmforge-credentials": CREDENTIAL_FILES,
    "bmforge-up-docs": UP_FILES,
    "bmforge-checkpoint": {"agents/openai.yaml": "skills/bmforge-checkpoint/agents/openai.yaml"},
    "bmforge-dl": {"agents/openai.yaml": "skills/bmforge-dl/agents/openai.yaml"},
    "bmforge-testing": {
        "agents/openai.yaml": "skills/bmforge-testing/agents/openai.yaml",
        "assets/test": "components/templates/testing/test.py",
        "assets/model.toml": "skills/bmforge-testing/assets/model.toml",
        "assets/obligations.toml": "skills/bmforge-testing/assets/obligations.toml",
        "assets/review.md": "skills/bmforge-testing/assets/review.md",
    },
    "bmforge-db-server": {"assets/DbMgr.py": DB_TEMPLATE},
    "bmforge-git": {"assets/Git.py": GIT_TEMPLATE},
    "bmforge-gif-animation": {"assets/GIFAnimation.py": GIF_TEMPLATE},
    "bmforge-bmcyber": {"assets/orders.json": "skills/bmforge-bmcyber/assets/orders.json"},
    "bmforge-security-events": {"assets/SecurityEvents.py": SECURITY_EVENTS_TEMPLATE},
    "bmforge-containerization": CONTAINER_FILES,
    "bmforge-graphics": GRAPHICS_FILES,
    "bmforge-github-pages": {
        "agents/openai.yaml": "skills/bmforge-github-pages/agents/openai.yaml",
        **{"assets/" + dest: path for dest, path in GITHUB_PAGES_ASSETS.items()},
    },
}
SKILL_GUIDES = {
    "bmforge-project": RELEASE_GUIDES,
    "bmforge-installation": INSTALLATION_GUIDES,
    "bmforge-github-pages": GITHUB_PAGES_GUIDES,
    "bmforge-http": (HEALTH,),
    "bmforge-zmq": (HEALTH,),
    "bmforge-db-server": (HEALTH,),
    "bmforge-bmcyber": (HEALTH,),
}
ENTRY_DIR = "skills/bmforge"
LOCK = Path(".agents/bmforge/lock.json")
MANAGER = Path(".agents/bmforge/manage.py")
DEFAULT_SOURCE_CACHE = Path.home() / ".cache/bmforge-upstream"


class SetupError(Exception):
    """A safe, user-facing failure."""


def git(*args, cwd=None, local_bytes=False):
    # A release comparison reads local Git objects, including binary assets.
    env = None
    if local_bytes:
        env = dict(os.environ, GIT_ALLOW_PROTOCOL="", GIT_NO_LAZY_FETCH="1",
                   GIT_NO_REPLACE_OBJECTS="1", GIT_OPTIONAL_LOCKS="0")
    result = subprocess.run(["git", *map(str, args)], cwd=cwd,
                            capture_output=True, text=not local_bytes, env=env, timeout=90)
    if result.returncode:
        error = result.stderr.decode(errors="replace") if local_bytes else result.stderr
        raise SetupError(f"Git {args[0]} failed: {error.strip()}")
    return result.stdout if local_bytes else result.stdout.strip()


@contextmanager
def source_checkout(source):
    """Use an explicit checkout or an ephemeral clone of the published branch."""
    if source and Path(source).is_dir():
        root = Path(source).resolve()
        if not (root / "skills/bmforge-project/SKILL.md").is_file():
            raise SetupError(f"Not a BMForge skill source: {root}")
        yield root, git("rev-parse", "HEAD", cwd=root)
        return
    with tempfile.TemporaryDirectory(prefix="bmforge-source-") as directory:
        remote = source or SOURCE_URL
        git("clone", "--quiet", "--depth", "1", "--branch", SOURCE_BRANCH,
            "--", remote, directory)
        root = Path(directory)
        yield root, git("rev-parse", "HEAD", cwd=root)


def project_root(project):
    root = Path(project).resolve()
    if not root.is_dir():
        raise SetupError(f"Project directory does not exist: {root}")
    actual = Path(git("rev-parse", "--show-toplevel", cwd=root)).resolve()
    if root != actual:
        raise SetupError("Run against the repository root, not a nested directory")
    return root


def selected_names(value, *, existing=False):
    names = [p.strip() for p in value.split(",") if p.strip()] if value else []
    if len(names) != len(set(names)):
        raise SetupError("Duplicate component selection")
    allowed = set(SKILLS)
    if not existing:
        allowed.difference_update(BASE_SKILLS)
        allowed.add("bmforge-installation")
    unknown = sorted(set(names) - allowed)
    if unknown:
        raise SetupError("Unknown component(s): " + ", ".join(unknown))
    return names


def require_components(names, installed=()):
    available = set(names) | set(installed)
    for name in names:
        for dependency in REQUIRES.get(name, ()):
            if dependency not in available:
                raise SetupError(f"{name} requires {dependency}; select both components or install the dependency first")


def bundle_paths(name):
    """Trace a project pin to its inputs without loading the bundle."""
    if name not in SKILLS:
        raise SetupError("Skill absent from this manager's catalogue. Review ownership with the project owner.")
    spec, snapshots = SKILLS[name]
    files = {"SKILL.md": f"skills/{name}/SKILL.md",
             "assets/up.md": f"skills/{name}/assets/up.md"}
    files.update(USDP_FILES)
    for guide in (*COMMON, *SKILL_GUIDES.get(name, ())):
        files["references/" + Path(guide).name] = guide
    if spec:
        files["references/specification.md"] = spec
    for snapshot in snapshots:
        files["references/source/" + snapshot.removeprefix("components/reference/")] = snapshot
    files.update(SKILL_FILES.get(name, {}))
    return files


def bundle(source, name):
    result = {}
    for destination, original in bundle_paths(name).items():
        path = source / original
        if not path.is_file() or path.is_symlink():
            raise SetupError(f"Missing regular BMForge source file: {original}")
        result[destination] = path.read_bytes()
    return result


def fingerprint(files):
    digest = sha256()
    for name, data in sorted(files.items()):
        digest.update(name.encode("utf-8") + b"\0")
        digest.update(sha256(data).digest())
    return digest.hexdigest()


def installed_bundle(directory):
    if not directory.is_dir() or directory.is_symlink():
        raise SetupError(f"Missing or invalid installed skill: {directory}")
    entries = {}
    # iterdir surfaces unreadable directories. A partial scan cannot prove a match.
    for file in directory.iterdir():
        if file.is_symlink():
            raise SetupError(f"Symlinks are not permitted in installed skills: {file}")
        if file.is_dir():
            for name, data in installed_bundle(file).items():
                entries[f"{file.name}/{name}"] = data
        elif file.is_file():
            entries[file.name] = file.read_bytes()
        else:
            raise SetupError(f"Non-regular file in installed skill: {file}")
    return entries


def spec_version(source, name):
    spec, _ = SKILLS[name]
    if spec is None:
        return "0.1.0"
    for line in (source / spec).read_text().splitlines():
        if line.startswith("spec_version: "):
            return line.split('"')[1]
    raise SetupError(f"Specification version missing for {name}")


def copy_bundle(directory, files):
    directory.mkdir(parents=True, exist_ok=False)
    for relative, content in files.items():
        output = directory / relative
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_bytes(content)


def write_json_atomic(path, value):
    with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=path.parent,
                                     prefix=".bmforge-", delete=False) as stream:
        candidate = Path(stream.name)
        try:
            json.dump(value, stream, indent=2, sort_keys=True)
            stream.write("\n")
            stream.flush()
            candidate.replace(path)
        finally:
            candidate.unlink(missing_ok=True)


def root_agents(bundles):
    lifecycle = []
    if "bmforge-installation" in bundles:
        lifecycle.append("Complete and test the disabled native install, upgrade and uninstall scripts "
                         "with `bmforge-installation`. Record the last successful version under BASE_DIR.")
    if "bmforge-containerization" in bundles:
        lifecycle.append("Follow `bmforge-containerization`. Configure container.json and the image build. "
                         "Request image publication through BMOps. Obtain separate approval for rollout.")
    return """# Project engineering instructions

## Use the process

Work with the human architect through [our Unified Process](.agents/skills/bmforge-up-docs/references/usdp.md).
Read that orientation at the start of a session. Follow the links that
matter to the question at hand. The project scenarios in [docs/up/README.md](docs/up/README.md)
give us shared names for the goals, decisions and evidence we discuss.

An idea, a failing test or a piece of code can start the conversation.
Relate it to the affected use case and explain which responsibility or
design choice is at stake. The architect decides intent and tradeoffs.
Distinguish what we agreed, what you infer and what you observed. Keep
those connections useful as the project evolves.

[Check upstream ownership](.agents/skills/bmforge-project/references/engineering-contract.md#check-upstream-ownership)
before fixing a defect or filling a gap. If another project we own is
responsible or ownership is unclear, stop before a local workaround.
Report the evidence to the architect and wait for authorization before
opening a GitHub issue or changing the upstream project.

## Project workspace

This project uses **pinned BMForge Codex skills**. It owns these copies.

Use the existing local checkout at `/opt/dev/<repo>` directly for project
work. Respect the actual directory name and case. Use a different workspace
or a separate Git worktree only when the user explicitly requests it.
Do not create an isolated checkout by default. Check the repository root,
current branch and local changes before editing. Preserve unrelated work.
If the local checkout is unavailable, report that before creating a copy.

Before the first BMForge-related edit in a Codex session, run the **read-only**,
**offline** update check from the repository root:

    python3 .agents/bmforge/manage.py check --project .

If this project's policy prohibits all Git commands, use the alternative:

    python3 .agents/bmforge/manage.py verify --project .

verify checks only local pinned-skill and manager hashes, with no Git, network or
writes; it does not check whether newer upstream skills exist.

The check reads a clean local BMForge main checkout at
~/.cache/bmforge-upstream (override with BMFORGE_SOURCE or --source).
It never fetches or clones. Refresh that checkout separately with
'git pull --ff-only', outside this check. "CURRENT" means current as of the
reported cached source revision, not necessarily the newest GitHub commit.
Report available changes or an unavailable check to the user. **Do not apply
updates**, reinstall skills, or replace approved technologies without explicit
user authorization. Continue using the pinned skills unless instructed otherwise.

Read `.agents/skills/bmforge-project/SKILL.md` for architecture. Every new app
also follows the pinned `bmforge-constants`, `bmforge-localization`,
`bmforge-credentials`, `bmforge-up-docs` and
`bmforge-checkpoint` skills.
Use `.agents/skills/bmforge-up-docs/SKILL.md` for each authorized iteration.
Every selected skill carries the orientation and linked topics locally.
Keep the PyPI package BMUml in this application's `requirements.txt`.
Use its packaged assets for UML in the application environment.
Use `.agents/skills/bmforge-checkpoint/SKILL.md` optionally after an
iteration and before every release. The full release checkpoint is mandatory.
Record a pass only for the exact clean commit reviewed. An iteration cannot
qualify. Use the UP release review to reconcile the affected scenarios,
test results and deployment evidence. Flag gaps against approved intent.
Keep project documentation current alongside the change. Edit the copies
under `docs/up/`, never the pins. A starter is unverified.
Always centralize programmatic identifiers, prepare
English localization keys from its first user-facing feature, and implement
each selected lifecycle before the first release.
For infrastructure, including HTTPS without a database, follow
[BMOps](.agents/skills/bmforge-project/references/engineering-contract.md#enterprise-it-services).
Declare only non-database secrets in credentials.json without values.
Use scripts/credentials.sh to verify them. Keep database provisioning,
grants, delivery and retirement with infrastructure operators. Never
remove infrastructure resources or their credentials during uninstall.
Add translations only when requested, never by guessing. Invoke other
components as needed.
Follow each selected skill's local
`references/specification.md` and approved module inventory. Never invent another
framework, database driver or plotting library as a shortcut.

Component selection and application-specific behaviour belong to this project's
requirements. A pinned skill is an instruction bundle, not executable app code.

For applications with more than one service, create an executable
`scripts/services` supporting `start` and `stop`. Run the application's
start/stop commands sequentially in an explicit order. Keep it simple;
no dependency awareness is required.

Implementation authorization gate: discussion, brainstorming, design and
proposed specifications do not authorize implementation. Read-only investigation
is permitted, but do not modify project files (including code, tests,
configuration or documentation), install dependencies or perform other
mutating work until the user explicitly authorizes the agreed scope.
A direct request to implement or fix counts; no magic words are required.
Once authorized, complete that scope, its tests and its changelog without
asking about every file. Pause for unapproved dependencies, architecture
or material scope expansion. Permission to implement does not authorize
commits, pushes, releases or deployments.

If this project pins `bmforge-dl`, follow `.agents/skills/bmforge-dl/SKILL.md`
automatically. Run `dl start` before every new or resumed task in that
project, including discussion, read-only review and skill installation.
Wait for success. Use DevLog for approved commits, merges and releases.

For EVERY completed logical change, including small code, tests, documentation,
configuration and maintenance work, update `CHANGELOG.md` under the single
`## [Unreleased]` heading before reporting completion or committing. Do not
wait for the release. Add or refresh one `### Summary` for each meaningful
feature, fix or operational improvement, even if only one change has occurred.
Maintain one Summary heading per section. Follow the pinned
`.agents/skills/bmforge-project/references/changelog-maintenance.md` guide.

Bootstrap provided `scripts/new-release.sh` with metadata and changelog.
""" + "\n".join(lifecycle) + """
Do not run release or deployment tools, commit, tag or push without explicit
user authorization. Once the user reviews and commits the scaffold on local
main, use `python3 .agents/bmforge/manage.py setup-branches --project . --dry-run`
to preview, then `setup-branches` with user approval to create local dev and
feat/maint-0.1.0. It never commits or pushes. Never re-create existing refs.
Read the pinned project's release-setup and creating-a-release references
before release work.
"""


def release_scaffold(bundles, name, subtype):
    """Adapt the established BMForge release templates without inventing a new script."""
    if (not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", name)
            or re.search(r"__[A-Z_]+__", name)):
        raise SetupError("--name must be a canonical Python class name, e.g. SnakeLab")
    if (not isinstance(subtype, str) or not subtype.strip() or len(subtype) > 255
            or any(ord(char) < 32 or ord(char) == 127 for char in subtype)
            or re.search(r"__[A-Z_]+__", subtype)):
        raise SetupError("--subtype must be a nonempty literal description without controls")
    slug = name.lower()
    files = {}
    templates = {dest: bundles["bmforge-project"]["assets/release/" + dest] for dest in RELEASE_TEMPLATES}
    native = "bmforge-installation" in bundles
    if native:
        for dest in NATIVE_SCRIPTS:
            templates[dest] = bundles["bmforge-installation"]["assets/" + dest]
    for destination, template in templates.items():
        text = template.decode("utf-8")
        text = text.replace("__PROJECT_NAME__", name).replace("__PROJECT_SLUG__", slug)
        if "__PROJECT_" in text:
            raise SetupError(f"Unresolved project placeholder in {destination}")
        files[destination] = text.encode("utf-8")
    if "bmforge-containerization" in bundles:
        if not re.fullmatch(r"[a-z][a-z0-9]*", slug):
            raise SetupError("Use an alphanumeric --name for a container repository")
        distribution = b"both" if native else b"container"
        files["scripts/new-release.sh"] = files["scripts/new-release.sh"].replace(
            b'readonly distribution="native"', b'readonly distribution="' + distribution + b'"')
        for asset in CONTAINER_FILES:
            if asset.startswith("assets/"):
                files[asset.removeprefix("assets/")] = bundles["bmforge-containerization"][asset]
        recipe = json.loads(files["container.json"])
        recipe.update(repository=slug, project=f"__OWNER__/{slug}")
        files["container.json"] = (json.dumps(recipe, indent=2) + "\n").encode()
    for asset in CREDENTIAL_FILES:
        content = bundles["bmforge-credentials"][asset]
        files[asset.removeprefix("assets/")] = content.replace(b"__PROJECT_SLUG__", slug.encode())
    template = bundles["bmforge-constants"]["assets/DProject.py"].decode("utf-8")
    if template.count("class DProject:") != 1 or template.count('"__PROJECT_SUBTYPE__"') != 1:
        raise SetupError("Canonical project constants template has changed unexpectedly")
    text = template.replace("class DProject:", f"class D{name}:")
    text = text.replace("__PROJECT_SLUG__", slug)
    text = text.replace('"__PROJECT_SUBTYPE__"', json.dumps(subtype, ensure_ascii=False))
    if "__PROJECT_" in text:
        raise SetupError("Unresolved project placeholder in constants")
    files[f"{slug}/constants/D{name}.py"] = text.encode("utf-8")
    return files


def up_scaffold(bundles, pins, *, scaffold=None):
    """Prepare editable scenarios separately from the immutable skill assets."""
    files = {}
    if "bmforge-up-docs" in bundles:
        files["docs/up/README.md"] = bundles["bmforge-up-docs"]["assets/README.md"]
    for name, bundle_files in bundles.items():
        slug = name.removeprefix("bmforge-")
        text = bundle_files["assets/up.md"].decode("utf-8")
        text = text.replace("__SPEC_VERSION__", pins[name]["spec_version"])
        files[f"docs/up/components/{slug}.md"] = text.encode("utf-8")
    if scaffold is not None:
        # Link only files the new project actually receives.
        links = {}
        for path in scaffold:
            if path.startswith("scripts/credentials.") or path == "credentials.json":
                slug = "credentials"
            elif "/constants/" in path:
                slug = "constants"
            elif path in ("CHANGELOG.md", "scripts/new-release.sh"):
                slug = "project"
            elif "assets/" + path in CONTAINER_FILES:
                slug = "containerization"
            elif path in NATIVE_SCRIPTS or path in RELEASE_TEMPLATES:
                slug = "installation" if "bmforge-installation" in bundles else "project"
            else:
                raise SetupError(f"Missing scenario for project file: {path}")
            links.setdefault(slug, []).append(f"- [`{path}`](../../../{path})")
        for slug, items in links.items():
            block = "\n" + "\n".join(items) + "\n"
            files[f"docs/up/components/{slug}.md"] += block.encode("utf-8")
    return files


def check_scaffold_destinations(root, files, *, preserve=False):
    """Return safe new files. Explicit documentation adoption skips owned files."""
    missing = {}
    for relative, content in files.items():
        path = root / relative
        directory = path.parent
        while directory != root:
            if directory.is_symlink() or (directory.exists() and not directory.is_dir()):
                raise SetupError(f"Unsafe existing parent for project file: {relative}")
            directory = directory.parent
        if preserve and not path.is_symlink() and path.is_file():
            continue
        if path.exists() or path.is_symlink():
            raise SetupError(f"Project file already exists; refusing overwrite: {relative}")
        missing[relative] = content
    return missing


def write_scaffold(root, files, created_files, created_directories):
    for relative, content in files.items():
        target = root / relative
        missing = []
        directory = target.parent
        while directory != root and not directory.exists():
            missing.append(directory)
            directory = directory.parent
        for directory in reversed(missing):
            directory.mkdir()
            created_directories.append(directory)
        with target.open("xb") as stream:
            created_files.append(target)
            stream.write(content)
        if relative.endswith(".sh"):
            target.chmod(0o755)


def remove_scaffold(created_files, created_directories):
    for path in reversed(created_files):
        path.unlink(missing_ok=True)
    for directory in reversed(created_directories):
        directory.rmdir()


def prepare_pins(source, revision, names, *, include_manager=False):
    """Attribute only committed inputs to the revision recorded in each pin."""
    bundles = {name: bundle(source, name) for name in names}
    inputs = {path for name in names for path in bundle_paths(name).values()}
    if include_manager:
        inputs.add(f"{ENTRY_DIR}/scripts/manage.py")
    if git("status", "--porcelain", "--untracked-files=all", "--ignored", "--", *sorted(inputs), cwd=source):
        raise SetupError("Selected BMForge inputs have uncommitted changes")
    pins = {name: {"spec_version": spec_version(source, name),
                   "sha256": fingerprint(files),
                   "source_commit": revision}
            for name, files in bundles.items()}
    return bundles, pins


def initial_install(repository, names):
    with source_checkout(repository) as (source, revision):
        bundles, pins = prepare_pins(source, revision, names, include_manager=True)
        manager = (source / ENTRY_DIR / "scripts/manage.py").read_bytes()
    lock = {"schema": 1, "repository": repository or SOURCE_URL, "branch": SOURCE_BRANCH,
            "source_commit": revision, "manager_sha256": sha256(manager).hexdigest(),
            "skills": pins}
    return bundles, manager, lock


def start_init(args):
    root = project_root(args.project)
    if any(os.path.lexists(root / path) for path in (".agents", "AGENTS.md")):
        raise SetupError("Refusing to overwrite existing .agents/ or AGENTS.md")
    selected = selected_names(args.components)
    names = list(BASE_SKILLS)
    if "bmforge-containerization" in selected or "bmforge-installation" in selected:
        names.remove("bmforge-installation")
    names.extend(selected)
    require_components(names)
    bundles, manager_source, lock = initial_install(args.source, names)
    scaffolding = release_scaffold(bundles, args.name, args.subtype)
    scaffolding.update(up_scaffold(bundles, lock["skills"], scaffold=scaffolding))
    scaffolding["AGENTS.md"] = root_agents(bundles).encode()
    check_scaffold_destinations(root, scaffolding)
    base = root / ".agents"
    created_files = []
    created_directories = []
    try:
        (root / LOCK.parent).mkdir(parents=True)
        (root / MANAGER).write_bytes(manager_source)
        for name, files in bundles.items():
            copy_bundle(root / ".agents/skills" / name, files)
        write_json_atomic(root / LOCK, lock)
        write_scaffold(root, scaffolding, created_files, created_directories)
    except BaseException:
        remove_scaffold(created_files, created_directories)
        if base.exists():
            shutil.rmtree(base)
        raise
    print(f"Installed {len(names)} pinned BMForge skill(s) from {lock['source_commit'][:12]}:")
    for name in names:
        print(f"  {name} ({lock['skills'][name]['spec_version']})")
    print(f"Prepared project files for {args.name}, including scripts/new-release.sh and docs/up/README.md")
    if "bmforge-containerization" in bundles:
        print("Replace __OWNER__ in container.json and prepare Containerfile and .containerignore before use.")
    print("Install BMUml from PyPI in your application environment with: python -m pip install -r requirements.txt")
    print("Release tooling is not executed; review and commit the scaffold on local main.")
    print("After explicit approval, create local dev/feature branches with:")
    print("  python3 .agents/bmforge/manage.py setup-branches --project . --dry-run")
    print("  python3 .agents/bmforge/manage.py setup-branches --project .")
    print("No remote branches are pushed automatically.")
    print("Check updates with:")
    print("  python3 .agents/bmforge/manage.py check --project .")


def check_agent_directories(root):
    for directory in (root / ".agents", root / ".agents/skills", root / LOCK.parent):
        if directory.is_symlink() or (directory.exists() and not directory.is_dir()):
            raise SetupError(f"Unsafe existing agent directory: {directory}")


def start_attach(args):
    """Pin selected skills in an existing repository without adopting its architecture."""
    root = project_root(args.project)
    names = selected_names(args.components, existing=True)
    if not names:
        raise SetupError("Select at least one component to attach")
    require_components(names)
    agents = root / ".agents"
    skills_dir = agents / "skills"
    manager_dir = root / LOCK.parent

    # Existing agent instructions and third-party skills are entirely project-owned.
    check_agent_directories(root)
    if manager_dir.exists():
        raise SetupError("BMForge management directory already exists; use 'add' for managed projects")
    for name in names:
        path = skills_dir / name
        if os.path.lexists(path):
            raise SetupError(f"Skill already exists; refusing overwrite: {path}")

    bundles, manager_source, lock = initial_install(args.source, names)
    lock["mode"] = "attached"
    created_directories = []
    created_bundles = []
    try:
        for directory in (agents, skills_dir, manager_dir):
            if not directory.exists():
                directory.mkdir()
                created_directories.append(directory)
        for name, files in bundles.items():
            target = skills_dir / name
            created_bundles.append(target)
            copy_bundle(target, files)
        (root / MANAGER).write_bytes(manager_source)
        write_json_atomic(root / LOCK, lock)
    except BaseException:
        (root / LOCK).unlink(missing_ok=True)
        (root / MANAGER).unlink(missing_ok=True)
        for directory in reversed(created_bundles):
            if directory.exists():
                shutil.rmtree(directory)
        for directory in reversed(created_directories):
            directory.rmdir()
        raise

    print(f"Attached {len(names)} pinned BMForge skill(s) from {lock['source_commit'][:12]}:")
    for name in names:
        print(f"  {name} ({lock['skills'][name]['spec_version']})")
    print("Existing AGENTS.md, application files, release tooling and Git branches were not changed.")
    print("Include bmuml==1.2.0 from PyPI in the application's dependencies with the owner's approval.")
    print("Check pinned skills with: python3 .agents/bmforge/manage.py check --project .")
    print("Add further skills with: python3 .agents/bmforge/manage.py add --project . --components NAME")


def load_lock(root):
    check_agent_directories(root)
    if (root / LOCK).is_symlink():
        raise SetupError("Refusing a symlinked BMForge lock")
    try:
        value = json.loads((root / LOCK).read_text(encoding="utf-8"))
    except (OSError, ValueError) as error:
        raise SetupError(f"Missing or invalid BMForge lock: {error}") from error
    if not isinstance(value, dict) or value.get("schema") != 1 or not isinstance(value.get("skills"), dict):
        raise SetupError("Unsupported BMForge lock format")
    if not (root / MANAGER).is_file():
        raise SetupError("Project-local BMForge manager is missing")
    return value


def start_add(args):
    root = project_root(args.project)
    lock = load_lock(root)
    names = selected_names(args.components, existing=True)
    if not names:
        raise SetupError("Select at least one additional component")
    require_components(names, lock["skills"])
    present = sorted(set(names) & set(lock["skills"]))
    if present:
        raise SetupError("Already installed, will not overwrite: " + ", ".join(present))
    for name in names:
        if os.path.lexists(root / ".agents/skills" / name):
            raise SetupError(f"Untracked local skill path exists: {name}")
    with source_checkout(args.source or lock["repository"]) as (source, revision):
        bundles, pins = prepare_pins(source, revision, names)
    docs = {}
    if lock.get("mode") != "attached" and "bmforge-up-docs" in lock["skills"]:
        docs = up_scaffold(bundles, pins)
        check_scaffold_destinations(root, docs)
    created = []
    created_files = []
    created_directories = []
    try:
        for name, files in bundles.items():
            target = root / ".agents/skills" / name
            created.append(target)
            copy_bundle(target, files)
        write_scaffold(root, docs, created_files, created_directories)
        lock["skills"].update(pins)
        write_json_atomic(root / LOCK, lock)
    except BaseException:
        remove_scaffold(created_files, created_directories)
        for path in created:
            if path.is_dir() and not path.is_symlink():
                shutil.rmtree(path)
        raise
    for name in names:
        print(f"ADDED {name} ({pins[name]['spec_version']}) at source revision {revision[:12]}")
    print("Existing installed skills were not modified.")
    if docs:
        print("Created new component scenarios under docs/up/components/.")


def start_docs(args):
    """Explicitly adopt project documentation from local pins, preserving edits."""
    root = project_root(args.project)
    lock = load_lock(root)
    pins = lock["skills"]
    if "bmforge-up-docs" not in pins:
        raise SetupError("Select bmforge-up-docs before creating project documentation")
    bundles = {}
    for name, pin in pins.items():
        if name not in SKILLS:
            raise SetupError(f"Unknown pinned skill: {name}")
        files = installed_bundle(root / ".agents/skills" / name)
        if fingerprint(files) != pin["sha256"] or "assets/up.md" not in files:
            raise SetupError(f"Missing or modified documentation bundle: {name}")
        bundles[name] = files
    docs = up_scaffold(bundles, pins)
    missing = check_scaffold_destinations(root, docs, preserve=True)
    created_files = []
    created_directories = []
    try:
        write_scaffold(root, missing, created_files, created_directories)
    except BaseException:
        remove_scaffold(created_files, created_directories)
        raise
    print(f"Created {len(missing)} files under docs/up/. Existing documentation was preserved.")


def local_update_source(explicit, recorded):
    """Find a clean, committed BMForge checkout without network access."""
    candidate = explicit or os.environ.get("BMFORGE_SOURCE")
    if not candidate and isinstance(recorded, str) and Path(recorded).is_dir():
        candidate = recorded
    source = (Path(candidate).expanduser() if candidate else DEFAULT_SOURCE_CACHE).resolve()
    if not source.is_dir():
        raise SetupError(
            f"Local BMForge source unavailable: {source}. "
            "Create or refresh a checkout separately, or set BMFORGE_SOURCE/--source"
        )
    if Path(git("rev-parse", "--show-toplevel", cwd=source)).resolve() != source:
        raise SetupError(f"BMForge source must be a Git repository root: {source}")
    if git("symbolic-ref", "--quiet", "--short", "HEAD", cwd=source) != SOURCE_BRANCH:
        raise SetupError(f"BMForge source must be on {SOURCE_BRANCH}: {source}")
    if git("status", "--porcelain", "--untracked-files=all", cwd=source):
        raise SetupError(f"BMForge source has local changes: {source}; use a clean dedicated checkout")
    return source


def local_pin_integrity(root, lock):
    """Keep verified files for comparison without rereading a changing installation."""
    intact = {}
    modified = []
    for name, installed in sorted(lock["skills"].items()):
        directory = root / ".agents/skills" / name
        try:
            files = installed_bundle(directory)
            if fingerprint(files) == installed["sha256"]:
                intact[name] = files
            else:
                modified.append(name)
        except (OSError, SetupError):
            modified.append(name)
    manager = root / MANAGER
    manager_changed = (not manager.is_file() or manager.is_symlink()
                       or sha256(manager.read_bytes()).hexdigest() != lock["manager_sha256"])
    return modified, manager_changed, intact


def report_local_changes(modified, manager_changed):
    for name in modified:
        print(f"LOCALLY MODIFIED {name}: installed snapshot differs from the lock; nothing changed")
    if manager_changed:
        print("LOCALLY MODIFIED manager: pinned script differs from the lock")


def start_verify(args):
    """Verify only local pins, even in an app that prohibits every Git command."""
    root = Path(args.project).expanduser().resolve()
    if not root.is_dir():
        raise SetupError(f"Project directory does not exist: {root}")
    lock = load_lock(root)
    modified, manager_changed, _ = local_pin_integrity(root, lock)
    report_local_changes(modified, manager_changed)
    if not modified and not manager_changed:
        print("All local BMForge pins have valid hashes.")
    print("Integrity only: no Git commands, network requests, update checks or writes.")
    return 1 if modified or manager_changed else 0


def start_check_entry(args):
    """Compare a global entry point to a named local revision, independent of project pins."""
    source = project_root(Path(args.source).expanduser())
    installed = Path(args.installed).expanduser()
    commit = git("rev-parse", "--verify", "--end-of-options", args.revision + "^{commit}",
                 cwd=source, local_bytes=True).decode("ascii").strip()
    tree = git("ls-tree", "-rz", f"{commit}:{ENTRY_DIR}", cwd=source, local_bytes=True)
    expected = {}
    for line in tree.split(b"\0"):
        if not line:
            continue
        metadata, path = line.split(b"\t", 1)
        mode, kind, oid = metadata.split()
        if kind != b"blob" or mode not in (b"100644", b"100755"):
            raise SetupError(f"Entry point contains a non-regular file: {path!r}")
        expected[os.fsdecode(path)] = oid.decode("ascii")
    if not {"SKILL.md", "scripts/manage.py"} <= expected.keys():
        raise SetupError(f"Incomplete BMForge entry point at {commit}")

    actual = installed_bundle(installed)
    changed = sorted(name for name in actual.keys() & expected.keys()
                     if actual[name] != git("cat-file", "blob", expected[name], cwd=source, local_bytes=True))
    missing = sorted(expected.keys() - actual.keys())
    extra = sorted(actual.keys() - expected.keys())
    print(json.dumps({"commit": commit, "installed": str(installed.absolute()),
                      "missing": missing, "changed": changed, "extra": extra}, sort_keys=True))
    return 1 if missing or changed or extra else 0


def report_skill_updates(source, revision, pins, intact):
    """Group file differences by source so a shared change is reviewed once."""
    available = []
    affected = {}
    incomplete = False
    for name, installed in sorted(pins.items()):
        try:
            new = bundle(source, name)
            version = spec_version(source, name)
        except (SetupError, OSError) as error:
            print(f"UPDATE CHECK UNAVAILABLE {name}: {error}", file=sys.stderr)
            incomplete = True
            continue
        if fingerprint(new) == installed["sha256"]:
            if name in intact:
                print(f"CURRENT {name}: {installed['spec_version']}")
            continue

        available.append(name)
        print(f"UPDATE AVAILABLE {name}: installed {installed['spec_version']}, "
              f"available {version} ({revision[:12]})")
        if name not in intact:
            print(f"  File comparison unavailable for modified pin {name}")
            continue

        previous = intact[name]
        for dest, path in bundle_paths(name).items():
            if previous.get(dest) != new[dest]:
                affected.setdefault(path, []).append(name)
        for dest in sorted(previous.keys() - new.keys()):
            print(f"  REMOVED FROM BUNDLE {name}: {dest}")

    for path, names in sorted(affected.items()):
        print(f"CHANGED INPUT {path}: {', '.join(names)}")
    return available, incomplete


def start_check(args):
    root = project_root(args.project)
    lock = load_lock(root)
    modified, manager_changed, intact = local_pin_integrity(root, lock)
    report_local_changes(modified, manager_changed)
    try:
        local_source = local_update_source(args.source, lock.get("repository"))
        with source_checkout(local_source) as (source, revision):
            print(f"LOCAL SOURCE {revision[:12]} ({source}); no network request. Refresh separately to check newer upstream changes.")
            available, incomplete = report_skill_updates(source, revision, lock["skills"], intact)
            script = (source / "skills/bmforge/scripts/manage.py").read_bytes()
            if sha256(script).hexdigest() != lock["manager_sha256"]:
                available.append("manager")
                print(f"UPDATE AVAILABLE manager: available in {revision[:12]}")
    except (SetupError, OSError, subprocess.TimeoutExpired) as error:
        print(f"UPDATE CHECK UNAVAILABLE: {error}; installed skills were not changed", file=sys.stderr)
        return 2
    if available:
        print("User approval required for any upgrade. No updates were applied.")
    if incomplete:
        print("Incomplete update check. No files were changed.", file=sys.stderr)
        return 2
    if not available and not modified and not manager_changed:
        print("All pinned BMForge skills are current against the local source snapshot. No files were changed.")
    return 1 if modified or manager_changed else 0


def ref_exists(root, reference):
    """Check an exact Git ref without interpreting its name as a pattern."""
    result = subprocess.run(
        ["git", "show-ref", "--verify", "--quiet", reference],
        cwd=root, capture_output=True, text=True, timeout=90,
    )
    if result.returncode not in (0, 1):
        raise SetupError(f"Cannot inspect Git ref {reference}: {result.stderr.strip()}")
    return result.returncode == 0


def start_setup_branches(args):
    """Create local release branches after the user's reviewed initial commit."""
    root = project_root(args.project)
    lock = load_lock(root)
    if lock.get("mode") == "attached":
        raise SetupError("Branch setup is for new BMForge projects, not attached repositories")
    main = "main"
    feature = args.feature
    if feature in (main, "dev") or not feature.startswith("feat/"):
        raise SetupError("Use a distinct feat/ branch name for the first feature")
    git("check-ref-format", "--branch", feature, cwd=root)
    if not ref_exists(root, "refs/heads/main"):
        raise SetupError("Commit the bootstrap scaffold on a local main branch before setting up release branches")
    if git("symbolic-ref", "--quiet", "--short", "HEAD", cwd=root) != main:
        raise SetupError("Switch to local main before setting up release branches")
    if git("status", "--porcelain", "--untracked-files=all", cwd=root):
        raise SetupError("Commit or stash all project changes before setting up release branches")
    for name in ("dev", feature):
        if ref_exists(root, f"refs/heads/{name}"):
            raise SetupError(f"Local {name} already exists; inspect existing branches instead of overwriting")
        if ref_exists(root, f"refs/remotes/origin/{name}"):
            raise SetupError(f"origin/{name} already exists; inspect and track it instead of creating a divergent branch")
    if args.dry_run:
        print(f"READY to create local dev and {feature} from main. Nothing changed.")
        return
    git("branch", "dev", "main", cwd=root)
    try:
        git("switch", "-c", feature, "dev", cwd=root)
    except (SetupError, OSError, subprocess.TimeoutExpired):
        # Both names were absent at preflight. Roll back only new local refs.
        if ref_exists(root, f"refs/heads/{feature}"):
            git("branch", "-D", feature, cwd=root)
        git("branch", "-D", "dev", cwd=root)
        raise
    print(f"Created local dev and {feature} at the initial main commit.")
    print("No commit, remote branch, tag or push was created by this command.")


def main(argv=None):
    parser = ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="action", required=True)
    entry = sub.add_parser("check-entry", help="Compare an installed entry point with a local Git revision")
    entry.add_argument("--source", required=True, help="Local BMForge Git repository root")
    entry.add_argument("--revision", required=True, help="Target tag or commit")
    entry.add_argument("--installed", required=True, help="Installed bmforge skill directory")
    for action in ("init", "attach", "add", "docs", "check", "verify", "setup-branches"):
        cmd = sub.add_parser(action)
        cmd.add_argument("--project", default=".", help="Existing Git repository root")
        if action in ("init", "attach", "add", "check"):
            cmd.add_argument("--source", help="BMForge checkout or Git remote (default: published main)")
        if action in ("init", "attach", "add"):
            cmd.add_argument("--components", default="", help="Comma-separated component skill names")
        if action == "init":
            cmd.add_argument("--name", required=True, help="Canonical application class name, e.g. SnakeLab")
            cmd.add_argument("--subtype", default="Application", help="CMDB application subtype")
        if action == "setup-branches":
            cmd.add_argument("--feature", default="feat/maint-0.1.0",
                             help="Initial feature branch (default: feat/maint-0.1.0)")
            cmd.add_argument("--dry-run", action="store_true",
                             help="Validate branch setup without writing refs")
    args = parser.parse_args(argv)
    try:
        return {"init": start_init, "attach": start_attach, "check-entry": start_check_entry,
                "add": start_add, "docs": start_docs, "check": start_check, "verify": start_verify,
                "setup-branches": start_setup_branches}[args.action](args) or 0
    except (SetupError, OSError, subprocess.TimeoutExpired) as error:
        print(f"BMForge: {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
