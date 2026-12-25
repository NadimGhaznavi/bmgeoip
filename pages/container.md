---
title: Active/passive refresh and K3s lookups
lang: en
locale: en-US
language_name: English
translation_key: bmgeoip-container
permalink: /pages/container/
---

Use this arrangement to keep lookups available when one worker is offline.
Wintermute and Neuromancer can each run the refresh tool. Both use the same
Galera database. Either K3s pod can serve a lookup.

## How refresh works

Both native timers check for a due refresh about every five minutes. The
weekly slot starts Sunday at 01:00 in America/Toronto. A new database starts
with the latest due slot. Missed runs coalesce into one catch-up.

One host claims the slot by updating the shared row in `GeoIpRefresh`.
Only a committed claim permits a download. The other host waits for the
next timer tick. The claim lasts ten minutes and the active host renews
it while processing. With a healthy cluster and standby, takeover normally
starts within about 16 minutes of the last renewal. Either host may win
the next election.

The owner downloads to temporary scratch space. If TLS rejects a record
while reading an archive, the owner discards that download and fetches
that archive once more over a fresh verified connection. A second failure
leaves the previous publication in place.

The owner validates the CSVs,
reuses unchanged families and stages changed rows in batches of 1,000.
Each batch checks the claim number and expiry. The final transaction
publishes both families and marks the slot complete. Readers continue
using the previous publication through a failed import. A replacement
owner receives a higher claim number, so a late worker cannot publish.
The owner removes unreferenced rows before and after a refresh.

## Lookups

Use the private Service `lookup.bmgeoip.svc.cluster.local` from a cluster DNS client and the existing
[HTTP and ZeroMQ protocols]({{ site.baseurl }}{% link pages/api.md %}).
Both pods use a read-only database login. The lookup UI has no scheduling
controls. A database outage makes both pods unready.

| Request | Result in lookup mode |
| --- | --- |
| `GET /health` | HTTP 200 while the service responds |
| `GET /ready` | HTTP 200 when both published families are readable, otherwise 503 |
| `GET /api/data-status` | Published versions, row counts and claim numbers, or 503 |
| `GET /status-messages` | Empty list |
| `POST /api/download-schedule` | HTTP 405 |

See the [operator runbook](https://github.com/NadimGhaznavi/bmgeoip/blob/main/docs/container.md)
for prerequisites, installation and rollback. The
[standalone server]({{ site.baseurl }}{% link pages/server.md %}) keeps its
local schedule and database.

---

[Documentation index]({{ '/' | relative_url }})
