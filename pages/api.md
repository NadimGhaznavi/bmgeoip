---
title: HTTP and ZeroMQ API
lang: en
locale: en-US
language_name: English
translation_key: bmgeoip-api
permalink: /pages/api/
---

Send one IPv4 or IPv6 address over HTTP (default port `54300`) or ZeroMQ
(default port `54301`). Both interfaces are unauthenticated and intended for a trusted LAN.

[HTTP](#http) · [ZeroMQ](#zeromq) · [Result fields](#result-fields) · [How lookups work](#how-lookups-work)

## HTTP

```sh
server=http://localhost:54300
curl "$server/api/lookup?ip=8.8.8.8"
```

Supply one IPv4 or IPv6 address. Replies contain `ip`, numeric `ip_version`, and `results`. No match returns an empty array.

| Status | Meaning |
| --- | --- |
| 200 | Lookup completed |
| 400 | Invalid request or address |
| 503 | Lookup data unavailable |

Errors return `{"error":"..."}`.

## ZeroMQ

Send one JSON frame using a REQ socket connected to `tcp://<server>:54301`:

```json
{
  "protocol_version": 1,
  "sender": "my-client",
  "target": "bmgeoip",
  "method": "lookup",
  "payload": {"ip": "8.8.8.8"}
}
```

Replies use the same envelope. Successful payloads contain `status: "ok"`, `ip`, `ip_version`, and `results`. Errors contain `status: "error"` and an `error` object with `code` and `message`.

Set client timeouts and recreate the REQ socket after a timeout.

## Result fields

Each matching record contains these fields, all strings:

`ip_version`, `start_ip`, `end_ip`, `continent`, `country_code`, `country`, `state`, `city`, `zip`, `timezone`, `latitude`, `longitude`, `accuracy`, `source`.

## How lookups work

Both interfaces validate the address through the same lookup service.
It queries MariaDB for every range that contains the address, including
overlapping ranges. Invalid addresses never reach the database.

[![HTTP and ZeroMQ send one address to the same service. It queries MariaDB and returns matching ranges as JSON, or an empty list.]({{ '/pages/images/lookup.en.svg' | relative_url }})]({{ '/pages/images/lookup.en.svg' | relative_url }})

## Other HTTP endpoints

The [lookup container]({{ site.baseurl }}{% link pages/container.md %})
reports the published dataset and leaves scheduling to the native refreshers.
The standalone server provides these endpoints.

- `POST /api/download-schedule`: `{"enabled":true,"expression":"0 3 * * 0"}`
- `GET /status-messages`: recent activity
- `GET /api/data-status`: dataset progress
- `GET /health` and `/ready`: service checks

[Server setup]({{ site.baseurl }}{% link pages/server.md %})

---

[Documentation index]({{ '/' | relative_url }})
