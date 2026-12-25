---
title: BMGeoIP container operations
---

# BMGeoIP operator runbook

The cluster distribution has two native refresh installations, one Galera
catalog and one private lookup Service. Use the approved release checkout
on each host. Keep the previous service and its data available for rollback.

## Before activation

1. Arrange a separate empty catalog through BMOps using utf8mb4 and
   utf8mb4_unicode_ci. Have the operator review and apply `deploy/galera.sql`
   once as a durable schema owner with view definer rights. Never run it against
   the native schema. Verify cluster quorum, synchronized clocks and free space
   for both current and staged rows, indexes and replication on each member.
2. Use separate TLS-required accounts. Give each native writer SELECT and
   UPDATE on GeoIpRefresh, SELECT, INSERT and DELETE on GeoIpRows and SELECT,
   INSERT and UPDATE on GeoIpImport. Give the lookup account SELECT only on
   GeoIp and GeoIpImport. Keep DDL and provisioning credentials separate.
3. Deliver private files with DB_HOST=db.lab.osoyalce.com, DB_PORT=3306,
   DB_NAME, DB_USER, DB_PASSWORD and DB_CA, one assignment per line.
   DB_CA names a readable trust bundle. Omit DB_SOCKET. Require TLS 1.3
   with hostname verification. A private local socket is used in tests.
4. Rehearse a complete provider import and measure query latency, replication
   pressure, scratch space and runtime against the six-hour service limit.
   Compare both families to the source and investigate mismatched checksums.
   Approve the migration, publication and workload rollout separately.

## Native refresh hosts

Install Python 3.11+ with venv, systemd, flock, timezone data and CA roots.
Allow HTTPS to the provider and access to the database. Install the writer
settings as root-owned mode 0600 at `/etc/bmgeoip-refresh/database.env`.
Use a public CA bundle readable by the dynamic service user. Each native
release uses its own virtual environment under `/opt/prod/bmgeoip-refresh`.

Run on one worker at a time. Installation enables the timer immediately.
Coordinate a pause of the old native download schedule before activation.

```sh
sudo scripts/refresh-host install --check
sudo scripts/refresh-host install
systemctl status bmgeoip-refresh.timer
journalctl -u bmgeoip-refresh.service
```

Use `upgrade --check` then `upgrade` from a newer approved release, keeping
the other timer running. Confirm the local `.deployment-version` and timer
before proceeding. The command refuses to replace a running job. An activation
failure restores the prior installation. Use `uninstall --check` then
`uninstall` to retire one idle role. This preserves credentials, the database
and the other host. Retired files remain beside the installation.

Inspect owner, epoch, expires, completed_slot and completed_at on GeoIpRefresh
using operator access. Expect a single row and advancing heartbeats during
work. On interruption leave the row intact. Check the peer timer and wait
for expiry. Verify one completed slot, both GeoIpImport counts and representative
lookups. A conflicting claim can lose at commit. A connection failure during
commit requires checking the persisted slot before diagnosing a failed run.

## HTTPS download failures

Check `journalctl -u bmgeoip-refresh.service` for the IP family, attempt,
bytes written and TLS error. The family identifies the archive. It does
not identify the network path used to fetch it.

During a response read, `RECORD_LAYER_FAILURE` or
`DECRYPTION_FAILED_OR_BAD_RECORD_MAC` discards the partial file and allows
one new HTTPS GET for that family. The replacement must pass the length,
archive and CSV checks. After two failures check the peer timer and lease
expiry. Certificate verification failures need investigation before retrying.
Keep peer and hostname verification enabled. Compare client, remote address
and downloaded byte count if failures persist.

## Private K3s rollout

Use the BMOps publication procedure below. Confirm both worker labels,
database VIP, DNS policy and pull access first. Prepare the namespace and
its `bmgeoip-reader` Secret with `database.env` and `ca.pem`. Set DB_CA to
`/run/bmgeoip/ca.pem`. Render `deploy/k3s.yaml.in` with the verified 64-hex
digest in place of `__DIGEST__`. Keep the Service internal. Each pod runs as
UID 65532 with a read-only root and no host data mount.

Check both ready endpoints from a same-namespace test pod labelled
`bmgeoip-client=true`. Compare IPv4 and IPv6 over HTTP 54300 and ZeroMQ
54301. Verify a one-worker outage and recovery before switching any clients.
The Service reserves 10.43.0.53 in lab-islands. Check availability
before first use. MyCount's collector pods map geoip.osoyalce.com to that
address. Apply the BMOps MyCount egress policy in two steps. Allow the
lookup pods alongside the previous destination, roll one collector at a time,
verify actual lookups from both and remove the old destination. Disable the
native HTTP and ZeroMQ listeners only after all consumers have moved.
Keep both ports private. On rollback restore the native server, allow
the old destination, restore collector routing and verify it before resuming
the previous schedule. Suspend the new timers and withdraw the new workload. Retain
data, accounts, Secrets, receipts and the last verified digest.

## Private verification

Use Python 3.13 on Linux amd64 for the locked container test dependencies.
Run `scripts/test-container.sh` in a disposable checkout. Run `tests/galera`
with the prepared venv, Linux user and network namespaces, MariaDB, Galera,
rsync, OpenSSL and free space in /dev/shm. It creates three isolated members
and uses synthetic datasets. Run `tests/refresh-host /absolute/wheel/directory`
with the pinned PyMySQL wheel for a simulated systemd lifecycle test.

### Full-size rehearsal on 2026-12-25

The isolated three-member Galera fixture imported the 2026-12-22 provider
archives over loopback. It published 4,738,519 IPv4 rows and 1,530,606 IPv6
rows together in 580 seconds. Independent CSV counts, SHA-256 checksums and
128 sampled rows matched on verification. A second tick skipped the completed
slot. The tables occupied about 1.5 GiB per member. All 80 TLS lookup samples
returned a match in under 13 ms. The fixture used local storage and relaxed
log flushing. Measure production separately.

## Container troubleshooting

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
`~/.local/state/bmconhub/publications/bmgeoip/TAG/`. Match the commit,
platform and timestamp in `build-inputs`, the Podman version and the digest
against the catalog. A missing or conflicting receipt requires reconciliation
with the original publication evidence. Report failures without secrets.

## Deployment checks

Keep a record of the deployed digest and verify workload health after rollout.
Use BMOps for infrastructure.
For HTTPS verify the client route and certificate separately from issuance.
For a database verify delivery and migration state. Retain data and access on removal.
