# Development guidance

Read and follow [Coding Guidelines](pages/coding-guidelines.md) before making
development changes in this repository. That document is the canonical guide
for BMGeoIP's development style, documentation, verification, and release ownership.

Follow the [DevLog skill](.agents/skills/bmforge-dl/SKILL.md) automatically.
Run `dl start` in this checkout before every new or resumed BMGeoIP task,
including discussion, read-only checks and verification. Wait for success.
Use `dl commit`, `dl merge` and `dl publish` for authorized Git and release
operations. Restart tracking after a commit or merge before continuing.
Keep the timer running through publication and verification. Finish work
that has no closing commit or merge with `dl close "description"`.

For release images, use the pinned BMForge containerization and BMOps
skills. Request production publication with BMOps using bmops.json.
Wait for verified registry copies and separate rollout approval. Follow
[the operator runbook](docs/container.md) for infrastructure and recovery.

Apply these guidelines to new and modified files. Keep changes focused on the
requested task; existing content is not a reason to expand the scope into an
unrelated refactor.
