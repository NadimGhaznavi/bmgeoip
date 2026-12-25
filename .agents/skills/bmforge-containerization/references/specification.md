---
title: Containerization
lang: en
locale: en-US
language_name: English
component_id: "bmforge.containerization"
spec_version: "0.9.0"
spec_status: "draft"
translation_key: bmforge-component-containerization
---

**Component ID** `{{ page.component_id }}` · **Specification** `{{ page.spec_version }}` ({{ page.spec_status }})

Select `bmforge-containerization` independently. Sally builds an image from
an existing GitHub release tag, publishes it to BMConHub and records its
provenance. Infrastructure operators manage persistent resources.
The orchestrator deploys, upgrades and removes workloads. An image change
alone needs no resource operation. Container projects need no native installer.

## Project files

The pinned bundle contains the files in `components/templates/containerization/`.
Copy both scripts unchanged. Make the shell script executable. The
project owns the following inputs and supplies its own Containerfile.

| Project file | Purpose |
| --- | --- |
| `container.json` | One GitHub `owner/project`, lowercase image repository, platform, test command and smoke arguments |
| `Containerfile` and `.containerignore` | Digest-pinned base, locked dependencies, explicit runtime payload, unprivileged entry point and no credentials or developer files |
| `docs/container.md` | Diagnostic runbook linked to the exact source commit in the catalog |
| `scripts/container_tool.py` | Standard implementation and literal component marker |
| `scripts/publish-container.sh` | Build and publish an image |

The release recipe supplies `test` as a complete argument array and `smoke` as
arguments to the image entry point. Neither undergoes shell expansion. Use
`linux/amd64` or `linux/arm64` for a single target architecture. Provide any
test setup in the project's ordinary test command. Keep the runbook for
diagnosis. An operator should never have to replay its internal steps.

For skill upgrades, compare the project's scripts with the prior pinned files,
resolve any drift, then replace both scripts from the approved pin and test.
Project-owned inputs stay separate. No dependency on an installed BMForge
package, per-project forks or automatic upgrades.

## Request publication

With approval, application agents request publication through BMOps for
the exact release tag and application environment. Follow the project's
approved BMOps skill. If the skill or service is unavailable, stop and
report the gap. Never push or synchronize images directly.

Only the BMOps operator invokes the project publisher on Sally. The
BMConHub receipt identifies the primary image. BMOps records the request,
manages replication and verifies both copies. Check its verified publication
against the expected repository, commit and immutable digest. A pending or
failed request leaves the image ineligible. Report the event to the operator
for reconciliation. Rollout requires separate authorization.

## Publish on Sally

The BMOps approval workflow calls `scripts/publish-container.sh` with the
reviewed tag. Use the existing BMConHub publisher identity and protected mTLS files under
`~/.config/containers/certs.d/registry.lab.osoyalce.com/`. Set
`BMCONHUB_RECORDER` once to the absolute executable path of the existing
`scripts/record-publication` CLI with its dependencies on the publisher's
interpreter path. Use its provisioned writer credential. The default file
is `~/.config/bmconhub/publisher.json`. Keep DBA credentials out of builds.
Keep registry and recorder access on Sally.
The publisher performs these steps inside the approved workflow.

1. Lock the repository and exact tag in Sally's BMConHub receipt directory.
   Clone the GitHub release tag into temporary build space. Verify the tag's
   commit, clean checkout, project, image repository and required files. The
   release script publishes Git tags. No separate GitHub release object is required.
2. Check the registry over mTLS. Only HTTP 404 permits a new build. Run the
   released tests in a separate copy. Build the clean tree with Podman, OCI
   source, version and revision labels and the commit timestamp. Smoke-test
   the resulting image ID read-only, with networking disabled.
3. Save build inputs and Podman version. Recheck tag absence and push that
   tested ID with a digest receipt. Every publisher on Sally must share the
   same lock. Registry checks cannot exclude an unrelated writer.
4. Pull by digest and call the existing BMConHub recorder with checkout,
   repository, tag, digest, GitHub project and runbook. The recorder verifies
   the live tag digest and provenance before writing. Report the immutable
   reference only after success. Never edit the registry or catalog directly.

Keep the temporary workspace private (0700). Only the Git clone uses
umask 0022 inside it. With ordinary Linux permissions and no default ACL,
the build context has 0755 directories and tracked executables, and 0644
ordinary files. A plain `COPY` lets the non-root image user traverse the
package, import modules, read assets and run tracked commands without
write access to the root-owned payload. No project ACL setup is required.
Keep umask 0077 for the publisher, including lock and receipt creation.
Keep credentials outside the context and preserve their private modes.

A failed command exits nonzero. After a catalog outage the operator
resumes through BMOps. The publisher uses the matching receipt in
`~/.local/state/bmconhub/publications/REPOSITORY/TAG/`, skips building and
pushing and repeats verification and recording. Reconcile unknown existing
tags, missing evidence or changed inputs manually. Never overwrite a tag.

## Deployment boundary

The recipe accepts only the five publication fields above. The orchestrator
controls rollout and removal. Consult [BMOps]({{ site.baseurl }}{% link pages/component-bmops.md %})
for infrastructure. Check delivery and workload health independently.
Keep infrastructure outside the image and application removal inventory.

## Approved runtime modules

The scripts use Python 3.10+ on Linux with `argparse`, `fcntl`, `json`,
`os`, `pathlib`, `re`, `shutil`, `subprocess`, `sys` and `tempfile`.
External commands are POSIX sh and dirname, Git, curl, Podman, the project's
test command and BMConHub's existing recorder CLI. No runtime imports from BMForge or BMConHub.
Ask before extending the inventory.

## Acceptance checks

1. Attach the skill alone, verify every pinned file offline and detect
   template drift. Preserve project code and leave release tooling unchanged.
2. Test a tagged checkout, the actual entry points, smoke failure and
   rejection of missing tags, unknown registry state or mismatched receipts.
   Use a tagged package, asset and executable under a temporary parent
   without a default ACL. Check the modes above and private locks and
   receipts (0600). With plain `COPY` and `USER 65532:65532`, verify import,
   asset read and execution offline on a read-only root. Capture modes and
   ownership on failure. Disable registry and catalog writes.
3. Simulate a recorder outage. A repeat must record the original digest
   without a second build or push. Confirm that publication never provisions.
4. Reject infrastructure fields before publication. Verify the release
   checks require only the publisher for the container distribution.
5. Inspect a generated project offline. Its instructions, skill, runbook
   and scenario must direct agents to BMOps. Withhold the service or
   present a pending or failed request. Expect no direct publication or rollout.
6. In an authorized environment check BMOps verification of both copies
   and match the digest to the release and catalog. Report local simulation,
   managed publication and observed rollout separately.
