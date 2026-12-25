# Development guidance

Read and follow [Coding Guidelines](pages/coding-guidelines.md) before making
development changes in this repository. That document is the canonical guide
for BMGeoIP's development style, documentation, verification, and release ownership.

For release images, use the pinned BMForge containerization and BMOps
skills. Request production publication with BMOps using bmops.json.
Wait for verified registry copies and separate rollout approval. Follow
[the operator runbook](docs/container.md) for infrastructure and recovery.

Apply these guidelines to new and modified files. Keep changes focused on the
requested task; existing content is not a reason to expand the scope into an
unrelated refactor.
