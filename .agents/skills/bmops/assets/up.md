# BMOps · Request an additional application service

BMOps catalog protocol 1 · Application verification pending

## Use case and analysis

The owner of an HTTPS application needs persistent data in one environment.
The owner requests database access through the workstation CLI. The operator
reviews the exact change. BMOps retains the enrollment and HTTPS identity.
The application owns its migrations and verifies the delivered credential.

## Design and artifacts

Locate the application manifest, deployment target, credential binding,
migration entry point and workload smoke test. Record their paths in the application scenario.
Use the BMOps procedure in `docs/up/UC-007.md`
from the matching BMOps revision when available. Keep secrets out of the
manifest and evidence. Record the CLI version, catalog protocol, endpoint,
server revision and selected environment.

## Acceptance

Compare the initial and final resource IDs and certificate fingerprints.
Verify the catalog permits the change, the owner can request it, and only
a scoped operator can provision it. Check that a failed addition leaves
HTTPS available. Reconcile a lost response through status. Inspect both
services and verify the deployed application can read its own data after
restart. Record observed results separately for each supported target.
