---
title: Download the GeoIP datasets
lang: en
locale: en-US
language_name: English
translation_key: bmgeoip-geoip-source
permalink: /pages/geoip-source/
---

Download public [ipapi.is datasets](https://github.com/ipapi-is/ipapi) without credentials:

```python
from pathlib import Path
from bmgeoip.interface.GeoIpSource import GeoIpSource

directory = Path("/tmp/bmgeoip-data")
directory.mkdir(parents=True, exist_ok=True)
source = GeoIpSource()
source.download(4, directory / "ipv4.csv")
source.download(6, directory / "ipv6.csv")
```

Downloads are validated before replacing existing files. Failures preserve the previous dataset.

[Server setup]({{ site.baseurl }}{% link pages/server.md %}) · [API reference]({{ site.baseurl }}{% link pages/api.md %})

---

[Documentation index]({{ '/' | relative_url }})
