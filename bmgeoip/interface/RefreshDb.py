"""Each modifying transaction also writes the same replicated primary key."""
import pymysql

from bmgeoip.constants.DGeoIp import DGeoIp
from bmgeoip.interface.GeoIpDb import GeoIpDb


class LeaseLost(RuntimeError):
    """The dataset must not be published by this process."""


class RefreshDb:
    def __init__(self, db):
        self.db = db

    def now(self):
        rows = self.db.query('SELECT UTC_TIMESTAMP(6) AS current_utc FROM GeoIpRefresh WHERE singleton=1')
        if not rows:
            raise RuntimeError('Missing GeoIP refresh coordination row.')
        return rows[0]['current_utc']

    def claim(self, owner, slot):
        try:
            return self._claim(owner, slot)
        except pymysql.OperationalError as error:
            # Only a confirmed transaction abort during election is a lost race.
            # Never retry an ambiguous commit or a failed import in this tick.
            if error.args[0] != 1213:
                raise
            return None

    def _claim(self, owner, slot):
        # Read the new epoch inside the claiming transaction. Return only after
        # commit, since concurrent contenders on different Galera nodes can lose
        # certification at commit even if their local UPDATE matched.
        with self.db.transaction():
            changed = self.db.execute(
                'UPDATE GeoIpRefresh SET epoch=epoch+1, owner=%s, '
                'expires=UTC_TIMESTAMP(6)+INTERVAL 10 MINUTE '
                'WHERE singleton=1 AND (expires IS NULL OR expires<=UTC_TIMESTAMP(6)) '
                'AND (completed_slot IS NULL OR completed_slot<%s)', (owner, slot))
            if not changed:
                return None
            return self.db.query('SELECT epoch FROM GeoIpRefresh WHERE singleton=1')[0]['epoch']

    def renew(self, epoch):
        changed = self.db.execute(
            'UPDATE GeoIpRefresh SET heartbeat=heartbeat+1, '
            'expires=UTC_TIMESTAMP(6)+INTERVAL 10 MINUTE '
            'WHERE singleton=1 AND epoch=%s AND expires>UTC_TIMESTAMP(6)', (epoch,))
        if changed != 1:
            raise LeaseLost('GeoIP refresh lease expired or changed hands')

    def current(self, version, checksum):
        rows = self.db.query('SELECT epoch, records FROM GeoIpImport WHERE version=%s AND checksum=%s',
                             (version, checksum))
        return (rows[0]['epoch'], rows[0]['records'], checksum) if rows else None

    def stage(self, epoch, rows):
        columns = ', '.join(f'`{name}`' for name in DGeoIp.COLUMNS)
        placeholders = ','.join(['%s'] * (len(DGeoIp.COLUMNS) + 5))
        values = [(epoch, number, *(row[name] for name in DGeoIp.COLUMNS),
                   *GeoIpDb._range_values(row['start_ip'], row['end_ip'])) for number, row in rows]
        with self.db.transaction():
            self.renew(epoch)
            self.db.execute_many(
                f'INSERT INTO GeoIpRows (epoch, ordinal, {columns}, range_key, start_packed, end_packed) '
                f'VALUES ({placeholders})', values)

    def publish(self, epoch, slot, families):
        if set(families) != set(DGeoIp.VERSIONS) or any(r[1] <= 0 for r in families.values()):
            raise ValueError('Both IP families must be populated')
        with self.db.transaction():
            self.renew(epoch)
            for version, (generation, count, checksum) in families.items():
                self.db.execute(
                    'INSERT INTO GeoIpImport (version, epoch, records, checksum) VALUES (%s,%s,%s,%s) '
                    'ON DUPLICATE KEY UPDATE epoch=VALUES(epoch), records=VALUES(records), '
                    'checksum=VALUES(checksum)', (version, generation, count, checksum))
            self.db.execute('UPDATE GeoIpRefresh SET completed_slot=%s, completed_at=UTC_TIMESTAMP(6) '
                            'WHERE singleton=1 AND epoch=%s', (slot, epoch))

    def release(self, epoch):
        with self.db.transaction():
            self.renew(epoch)
            self.db.execute('UPDATE GeoIpRefresh SET owner=NULL, expires=NULL WHERE singleton=1 AND epoch=%s',
                            (epoch,))

    def discard_old(self, epoch):
        # Never scan past the current dataset in every delete batch.
        for version in DGeoIp.VERSIONS:
            old = self.db.query('SELECT DISTINCT epoch FROM GeoIpRows WHERE ip_version=%s AND epoch<%s '
                                'AND epoch NOT IN (SELECT epoch FROM GeoIpImport WHERE version=%s)',
                                (str(version), epoch, version))
            for row in old:
                while True:
                    with self.db.transaction():
                        self.renew(epoch)
                        removed = self.db.execute(
                            'DELETE FROM GeoIpRows WHERE epoch=%s AND ip_version=%s ORDER BY ordinal LIMIT 1000',
                            (row['epoch'], str(version)))
                    if removed < 1000:
                        break
