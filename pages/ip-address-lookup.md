---
title: Look up an IP address
lang: en
locale: en-US
language_name: English
translation_key: bmgeoip-ip-address-lookup
permalink: /pages/ip-address-lookup/
---

1. Open `http://localhost:54300/` on the server. From another device on the trusted network, replace `localhost` with the server name.
2. Under **IP Address Lookup**, enter one address, such as `8.8.8.8` or `2606:4700::1111`. Omit network prefixes and zone IDs.
3. Select **Look Up** to see the JSON response under **Lookup Results**.

[![The browser found one range containing 20.116.31.67 and displays the location fields as JSON.]({{ '/pages/images/ip-address-lookup.png' | relative_url }})]({{ '/pages/images/ip-address-lookup.png' | relative_url }})

## Read the result

Each entry in `results` describes a range that includes the address. Overlapping
ranges can produce several entries. An empty list means no range matched.
If the lookup data is unavailable, check **Dataset Status** and the server log.

[API reference]({{ site.baseurl }}{% link pages/api.md %}){: .btn}
[Web interface gallery]({{ site.baseurl }}{% link pages/gallery.md %}){: .btn}

---

[Documentation index]({{ '/' | relative_url }})
