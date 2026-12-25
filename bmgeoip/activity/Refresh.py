"""One scheduled job shared by independent native hosts."""
from datetime import timedelta, timezone
from hashlib import file_digest
from pathlib import Path
from tempfile import TemporaryDirectory
from time import monotonic
from zoneinfo import ZoneInfo

from bmgeoip.constants.DGeoIp import DGeoIp


def due_slot(utc, zone):
    local = utc.replace(tzinfo=timezone.utc).astimezone(ZoneInfo(zone))
    sunday = local.date() - timedelta(days=(local.weekday() + 1) % 7)
    if local.date() == sunday and local.hour < 1:
        sunday -= timedelta(days=7)
    return sunday


def refresh(store, source, owner, scratch, zone):
    slot = due_slot(store.now(), zone)
    epoch = store.claim(owner, slot)
    if epoch is None:
        return False
    # Never release on an ambiguous result. A surviving host can reclaim
    # an expired epoch on the next timer tick, using a new staging identity.
    store.discard_old(epoch)
    renewed = monotonic()

    def progress(*_):
        nonlocal renewed
        if monotonic() - renewed >= 30:
            store.renew(epoch)
            renewed = monotonic()

    families = {}
    with TemporaryDirectory(dir=scratch) as directory:
        for version in DGeoIp.VERSIONS:
            path = Path(directory) / f'ipv{version}.csv'
            source.download(version, path, progress=progress)
            with path.open('rb') as stream:
                checksum = file_digest(stream, 'sha256').hexdigest()
            existing = store.current(version, checksum)
            if existing:
                families[version] = existing
                continue
            batch = []
            count = 0
            for count, row in enumerate(source.rows(path, version), 1):
                batch.append((count, row))
                if len(batch) == 1000:
                    store.stage(epoch, batch)
                    batch.clear()
            if batch:
                store.stage(epoch, batch)
            families[version] = (epoch, count, checksum)
    store.publish(epoch, slot, families)
    store.discard_old(epoch)
    store.release(epoch)
    return True
