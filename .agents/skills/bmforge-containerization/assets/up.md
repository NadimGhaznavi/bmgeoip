# UC-CONTAINERIZATION · Publish a tested release image

[Project scenarios](../README.md) · [bmforge-containerization](../../../.agents/skills/bmforge-containerization/references/specification.md) `__SPEC_VERSION__` · [Pin](../../../.agents/bmforge/lock.json)

**Starter · unverified.** Confirm the project goal and record the decision before treating it as approved.

## Use case

An application owner needs a verified image of an approved release on both registries.

[Analysis](#analysis) · [Design](#design) · [Artifacts](#artifacts) · [Acceptance](#acceptance)

## Analysis

The builder identifies the release and tests it. The registry stores the image. The recorder associates its digest with the source.

## Design

Request publication through BMOps for the approved tag. The BMOps operator
invokes `scripts/publish-container.sh` and verifies both registry copies.
Match the verified repository, commit and digest before requesting a
separately authorized rollout.

**Pinned references only** — [`container_tool.py`](../../../.agents/skills/bmforge-containerization/assets/scripts/container_tool.py) · [`container.md`](../../../.agents/skills/bmforge-containerization/assets/docs/container.md)

## Acceptance

If the service is unavailable, stop and report the gap. A pending or
failed publication must never trigger a direct push or rollout.

Check a plain copy of a tagged package, asset and executable without a default ACL. The non-root user must import, read and execute them offline on a read-only root. Verify the workspace, locks and receipts remain private.

Exercise publication with fixtures. Simulate recorder failure and confirm a repeat verifies the receipt without rebuilding. Verify that publication has no infrastructure side effects.

**Evidence** — Not run. Link tests and record the revision and observed results.

## Artifacts

Link the recipe, Containerfile, publisher, diagnostic guide and publication tests.
