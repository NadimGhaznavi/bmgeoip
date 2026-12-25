# Container troubleshooting

Request publication through BMOps for the approved GitHub tag and environment.
Use the project's approved BMOps skill. If unavailable, stop and report the
gap. Give the operator the event ID if the request stalls or fails. Wait for
a verified publication and match the repository, commit and digest before
requesting a separately authorized rollout.

## Operator checks on Sally

Only the BMOps operator invokes `scripts/publish-container.sh` through the
approval workflow. A direct push skips replication and inventory.
Set `BMCONHUB_RECORDER` to the absolute executable
path of BMConHub's `scripts/record-publication` with its Python environment
active. Keep the existing publisher certificate, key, CA and writer
credential in their private stores. Use the default recorder credential
file unless the site provides a configured recorder command.

## Diagnose a failed release

| Last completed stage | Evidence and recovery |
| --- | --- |
| Checkout | Compare the remote tag's commit with the expected release. Inspect that commit's container.json, Containerfile and this document. |
| Tests or build | Check the released test command, pinned inputs and target platform. The test copy is separate from the image context. |
| Smoke test | Check the image entry point with the configured arguments, no network and a read-only root. |
| Push | Inspect the release receipt and the registry manifest. Never overwrite an existing tag or invent a lost digest. |
| Pull or record | Restore access to the registry or catalog and resume through BMOps. A matching receipt skips the build and push. |
| Replication | Ask the operator to reconcile the recorded digest and verify both copies before rollout. |

For a permission error, inspect file owners and modes in the image as
well as the runtime UID. A normal checkout inside the private workspace
uses 0755 for directories and tracked executables and 0644 for other
regular files. Check the executable bit in the tag and the Containerfile
copy destinations. Keep credentials, locks and receipts private.

Receipts live on Sally in
`~/.local/state/bmconhub/publications/REPOSITORY/TAG/`. Match the commit,
platform and timestamp in `build-inputs`, the Podman version and the digest
against the catalog. A missing or conflicting receipt requires reconciliation
with the original publication evidence. Report failures without secrets.

## Deployment checks

Keep a record of the deployed digest and verify workload health after rollout.
Use BMOps for infrastructure.
For HTTPS verify the client route and certificate separately from issuance.
For a database verify delivery and migration state. Retain data and access on removal.
