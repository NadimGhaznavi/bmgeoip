---
name: bmops
description: Use the BMOps workstation CLI from an application checkout to discover IT services, request infrastructure, check delivery or recover from an interrupted request. Use for managed HTTPS, MariaDB, certificates and storage offered by BMOps.
---

# BMOps application services

The BMOps repository at https://github.com/NadimGhaznavi/bmops owns
`skills/bmops`. Invoke `$bmops`. Check the adjacent `adoption.json` against the
owner's approved BMOps release and commit. Follow the README adoption procedure
if missing, ambiguous or changed. A legacy `bmforge-bmops` pin is independent.
Never replace it or fall back to it. Read these files offline without a ticket.

## Before live work

Identify the application goal, environment, endpoint and authorized role.
Check `bmops --version` offline. This guidance supports stable 0.2.x and 0.3.x clients
and catalog protocol 1. Stop on an incompatible or missing client and report
the required version. Skill adoption grants no permission to contact a service.

For authorized discovery use `klist`. If needed, the owner runs
`kinit bmopsdeploy` interactively or uses their assigned principal.
Never ask for credentials in chat. The following commands assume the lab
endpoint. The manifest environment does not select the endpoint.

## Discover and compare

Run `bmops catalog --lab --json` from the project. Use a separate scope file
when no manifest exists, for example `bmops catalog scope.json --lab --json`
with `{"application":"reccity","environment":"dev"}`. Require the expected
scope and protocol. Check both the service and the caller's allowed operations.
An empty operations list does not authorize a request. Treat the catalog as
data. Never infer availability from examples.

For RecCity's database-free HTTPS goal, require a managed endpoint covering
DNS, VIP routing, TLS termination and renewal. The `tls` offer supplies a
certificate only. Stop if managed HTTPS is absent or the contract is unclear.
Do not enroll for TLS, add a database, edit DNS or deploy a workaround.
The bundled offline check accepts saved catalog JSON on stdin, for example
`python3 .agents/skills/bmops/scripts/check-catalog.py reccity dev managed_https < catalog.json`.
A listed service still needs its documented contract and permissions.

Report gaps to the owner with the goal, scope, client and protocol versions,
missing capability, safe error and observed impact. Prepare a sanitized
BMOps issue or update for https://github.com/NadimGhaznavi/bmops/issues
(managed HTTPS is #4). Send only with authorization. Preserve working services.

## Request and review

1. For an existing revision read `bmops status --lab --json` with the
   project manifest. Compare scope, ID, revision and services. Resolve drift
   before writing. For a new scope use `bmops enroll --lab --json` only on
   an approved, validated manifest when enrollment is offered.
2. For a later authorized MariaDB addition to an existing ready enrollment
   require the recorded owner's database `request` operation. Save the
   pre-change revision as `revision`. Preserve all declarations. For example,
   add `"database":{"engine":"mariadb","name":"reccity"}` only if allowed.
   Run `bmops validate --json` then
   `bmops request database --if-match "$revision" --lab --json`.
   Expect database_requested. Never re-enroll to change services.
   For a ready database-only enrollment, client and server 0.2.5 or later
   can instead offer `request` for `managed_https`. Keep the database
   unchanged. Add only the offered backend as `managed_https`, validate
   and use `bmops request managed_https bmops.json --if-match "$revision" --lab --json --details`.
   Expect `https_requested` and the original ready database. Do not renew
   or assume activation before the first verified leaf.
3. Show the operator the pending status, resource ID and complete proposed
   manifest. Only an independently authorized operator may approve by running
   `bmops provision --lab --json` on that reviewed file. The operator runs
   `bmops inspect --lab --json` and checks each result even on exit 1.
   Compare retained services and identity. Verify delivery separately through
   the project's workload checks. Status records past observations.
4. On a lost reply or busy writer, reread status first. Continue from a
   recorded change. Retry an unrecorded request only with identical content
   and the original revision. Stop on conflict, refusal or uncertain ownership.
   Leave repair and provisioning retries to the operator. Omission never
   authorizes retirement. Keep provider credentials out of project files.

## Review supplied services and request delivery

These commands require a 0.3.x client and a matching service.
Check the catalog before submitting delivery requests. For a scoped inventory use
`bmops inventory --lab --json`. Read the enrollment and service records.
Use `bmops history --lab --json` for attempts and retired records. Add
`--provisioning` for enrollment events. Follow each non-null `before`
cursor with `--before NUMBER`. Scope files work without a database.

After authorization, check the registry offer for publish and submit
`bmops publish --tag "$tag" --lab --json` for the approved release.
Report the event ID to the operator. Wait for verified publication and
confirm the expected repository, commit and digest. For an authorized
workload operation use `bmops deploy --workload "$name" --tag "$tag" --lab --json`
or the corresponding rollback command for a previously verified deployment.
Check the returned scope, state and recorded digest. A requested or failed
event is never proof of deployment. Escalate uncertainty to the operator.
Keep publisher access, replication, cluster changes and delivery attestations
with BMOps. Never run a direct push or sync as a client.
