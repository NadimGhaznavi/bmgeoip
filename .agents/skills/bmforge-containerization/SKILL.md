---
name: bmforge-containerization
description: Prepare a release image and request managed publication through BMOps.
---

# Containerization

Apply [our Unified Process](references/usdp.md).
Use the [deployment view](references/usdp/deployment.md) to distinguish a published image from a running workload.

Read `references/specification.md` (bmforge.containerization 0.9.0),
`references/engineering-contract.md` and the project's own instructions.
Treat the bundled assets as the pinned implementation. Skill installation
never authorizes publication, provisioning, removal or application edits.

## Adopting the skill

1. Inspect the project, existing release tags, test command, runtime inputs,
   data and credential ownership. Confirm the project, repository, platform
   and any dedicated database. Resolve conflicting paths before writing.
2. For an existing project, when authorized copy both files from `assets/scripts/` to `scripts/`
   verbatim. Set the shell entry point executable (0755). Keep the
   Python helper beside them. Copy `assets/container.json` to the project
   root and `assets/docs/container.md` to `docs/container.md`. Customize only
   the recipe, runbook and application build inputs. Set the GitHub
   owner, repository and image inputs in `container.json`. Keep secrets out of
   source, logs and build contexts. For infrastructure, follow
   [BMOps](references/engineering-contract.md#enterprise-it-services). Use
   bmforge-credentials for separately delivered non-database secrets.
3. Write the application's root `Containerfile` and `.containerignore`.
   Pin the base image by digest and dependencies by version and hash.
   Copy only required runtime files. Run as a non-root user. Match the
   recipe's offline smoke arguments to the image entry point. Ensure the
   project test command can run in an isolated copy of a clean checkout.
4. Inspect the project diff and compare script bytes to the bundle. Run the
   specification's acceptance checks in temporary fixtures. Document
   prerequisites and failure diagnosis for this application. Report what
   still requires a lab test. Never run live operations simply to test the skill.

## Keeping the standard

On an approved skill upgrade, compare installed scripts against the previous
pin first. Report drift and resolve it deliberately. Replace both scripts
together from the new pin. Keep project settings and rerun the same checks.
If a requirement exceeds this contract, bring it back to BMForge rather than
adding per-project switches or a second publishing path.

## Request publication

With approval, request publication through BMOps for the exact release tag.
Follow the [publication contract](references/specification.md#request-publication)
and the project's approved BMOps skill. Stop if the skill or service is
unavailable. Only the BMOps operator invokes the publisher. A direct push
bypasses replication and inventory.

Wait for a verified publication matching the repository, commit and digest.
Rollout needs separate authorization. Check the running workload and
application health independently. Preserve infrastructure and data on removal.
