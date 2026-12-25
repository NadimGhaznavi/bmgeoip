"""MariaDB connection, bound queries, and transaction mechanics."""

from contextlib import contextmanager
from pathlib import Path
import ssl

import pymysql
from pymysql.cursors import DictCursor

from bmgeoip.constants.DGeoIp import DGeoIp
from bmgeoip.interface.DatabaseEnvironment import DatabaseEnvironment


class DbMgr:
    """Own one connection; create and close it within the worker using it."""

    def __init__(self, settings: Path = Path(DGeoIp.DATABASE_ENV), *, readonly=False, cluster=False) -> None:
        values = DatabaseEnvironment.read(settings)
        context = None
        if 'DB_CA' in values or cluster and not values.get('DB_SOCKET'):
            if values.get('DB_SOCKET') or not values.get('DB_CA') or pymysql.VERSION[:3] < (1, 2, 0):
                raise ValueError('TCP cluster connections require PyMySQL 1.2+ and DB_CA.')
            context = ssl.create_default_context(cafile=values['DB_CA'])
            context.minimum_version = ssl.TLSVersion.TLSv1_3
        self._connection = pymysql.connect(
            ssl=context, collation='utf8mb4_unicode_ci' if cluster else None,
            host=values['DB_HOST'], port=int(values['DB_PORT']),
            user=values['DB_USER'], password=values['DB_PASSWORD'], database=values['DB_NAME'],
            unix_socket=values.get('DB_SOCKET'), charset='utf8mb4', cursorclass=DictCursor,
            autocommit=True, connect_timeout=10, read_timeout=30, write_timeout=30,
            sql_mode='STRICT_ALL_TABLES,NO_ENGINE_SUBSTITUTION',
        )
        try:
            if cluster:
                self.execute("SET SESSION wsrep_sync_wait=1")
                if context:
                    self.require_primary()
            if readonly:
                self.execute('SET SESSION TRANSACTION READ ONLY')
        except BaseException:
            self.close()
            raise

    def require_primary(self):
        state = self.query(
            "SHOW GLOBAL STATUS WHERE Variable_name IN "
            "('wsrep_cluster_status','wsrep_ready','wsrep_local_state_comment')")
        values = {row['Variable_name'].lower(): row['Value'] for row in state}
        if (values.get('wsrep_cluster_status') != 'Primary'
                or values.get('wsrep_ready') != 'ON'
                or values.get('wsrep_local_state_comment') != 'Synced'
                or not self.query('SELECT @@session.wsrep_on AS enabled')[0]['enabled']):
            raise ConnectionError('A synchronized primary Galera member is required.')

    def execute(self, sql: str, params=()) -> int:
        with self._connection.cursor() as cursor:
            return cursor.execute(sql, params)

    def execute_many(self, sql: str, rows) -> None:
        with self._connection.cursor() as cursor:
            cursor.executemany(sql, rows)

    def query(self, sql: str, params=()) -> list[dict]:
        with self._connection.cursor() as cursor:
            cursor.execute(sql, params)
            return list(cursor.fetchall())

    @contextmanager
    def transaction(self):
        """Commit related writes together; keep DDL outside transactions."""
        self._connection.begin()
        try:
            yield
            self._connection.commit()
        except BaseException as error:
            try:
                self._connection.rollback()
            except BaseException:
                error.add_note('Database rollback also failed; discard this connection.')
            raise

    def close(self) -> None:
        self._connection.close()
