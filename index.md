---
title: BMGeoIP
layout: single
lang: en
locale: en-US
language_name: English
translation_key: bmgeoip-home
permalink: /
---

**Look up IPv4 and IPv6 addresses on your own network.**
BMGeoIP downloads public data from [ipapi.is](https://ipapi.is/) on a schedule.
Your browser and applications query the local MariaDB copy.

[Set up a server]({{ site.baseurl }}{% link pages/server.md %}){: .btn}
[Look up an IP]({{ site.baseurl }}{% link pages/ip-address-lookup.md %}){: .btn}
[API reference]({{ site.baseurl }}{% link pages/api.md %}){: .btn}

## Try a lookup

Once the server has imported the data, run this command on the same machine.

```sh
server=http://localhost:54300
curl "$server/api/lookup?ip=8.8.8.8"
```

The JSON response lists every matching IP range. An empty `results` array means
the lookup succeeded but no range matched. See the
[web interface gallery]({{ site.baseurl }}{% link pages/gallery.md %}) for a browser example.

## Run the service

- [Run a standalone server]({{ site.baseurl }}{% link pages/server.md %}) to handle lookups and scheduled downloads on one host.
- [Deploy on K3s]({{ site.baseurl }}{% link pages/container.md %}) to separate read-only lookup pods from the two hosts that refresh the shared Galera database.

## Develop with BMGeoIP

[How lookups work]({{ site.baseurl }}{% link pages/api.md %}#how-lookups-work) ·
[Download the CSV files]({{ site.baseurl }}{% link pages/geoip-source.md %}) ·
[Development setup]({{ site.baseurl }}{% link pages/development.md %}) ·
[Coding guidelines]({{ site.baseurl }}{% link pages/coding-guidelines.md %}) ·
[Changelog]({{ site.baseurl }}{% link CHANGELOG.md %})
