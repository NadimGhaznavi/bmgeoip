"""Shared refresh and lookup acceptance. Only disposable schemas are used."""
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta
from pathlib import Path
import os
from tempfile import TemporaryDirectory
from threading import Barrier
from unittest import TestCase

import pymysql

from bmgeoip.activity.Refresh import due_slot, refresh
from bmgeoip.interface.DatabaseEnvironment import DatabaseEnvironment
from bmgeoip.interface.DbMgr import DbMgr
from bmgeoip.interface.GeoIpLookup import GeoIpLookup
from bmgeoip.interface.GeoIpSource import GeoIpSource
from bmgeoip.interface.RefreshDb import LeaseLost, RefreshDb
from database_support import database_settings
from test_geoip_source import csv_data

ROOT = Path(__file__).resolve().parents[1]
ZONE = 'America/Toronto'


class Source(GeoIpSource):
    def __init__(self):
        super().__init__()
        self.countries = {4: 'Canada', 6: 'Canada'}
        self.break_v6 = False

    def download(self, version, destination, progress=None):
        data = csv_data(version, {'country': self.countries[version]})
        if self.break_v6 and version == 6:
            data = b'bad header'
        destination.write_bytes(data)


class ScheduleTests(TestCase):
    def test_slot_respects_sunday_one_am_and_dst(self):
        for month, day, hour in ((1, 4, 6), (7, 5, 5), (11, 1, 5)):
            when = datetime(2026, month, day, hour)
            self.assertEqual(due_slot(when, ZONE), when.date())
            self.assertEqual(due_slot(when - timedelta(seconds=1), ZONE), when.date() - timedelta(days=7))
            self.assertEqual(due_slot(when + timedelta(hours=1), ZONE), when.date())

    def test_only_certification_abort_is_a_lost_election(self):
        from unittest.mock import Mock

        db = Mock()
        db.transaction.side_effect = pymysql.OperationalError(1213, 'aborted')
        store = RefreshDb(db)
        self.assertIsNone(store.claim('worker', datetime.now().date()))
        db.transaction.side_effect = pymysql.OperationalError(2013, 'connection lost')
        with self.assertRaises(pymysql.OperationalError):
            store.claim('worker', datetime.now().date())

    def test_tcp_without_ca_rejected(self):
        with TemporaryDirectory() as temp:
            path = Path(temp) / 'settings'
            path.write_text('DB_HOST=db.invalid\nDB_PORT=3306\nDB_USER=test\nDB_NAME=geo\nDB_PASSWORD=\n')
            with self.assertRaisesRegex(ValueError, 'DB_CA'):
                DbMgr(path, cluster=True)


class SharedTests(TestCase):
    def setUp(self):
        self.root = Path(self.enterContext(TemporaryDirectory()))
        self.settings = database_settings(self, self.root / 'db.env')
        self.db = DbMgr(self.settings, cluster=True)
        self.addCleanup(self.db.close)
        for statement in (ROOT / 'deploy/galera.sql').read_text().split(';'):
            if statement.strip():
                self.db.execute(statement)
        self.store = RefreshDb(self.db)
        self.source = Source()
        self.lookup = GeoIpLookup(self.settings, cluster=True)

    def tick(self):
        return refresh(self.store, self.source, 'worker', self.root, ZONE)

    def expire(self):
        self.db.execute("UPDATE GeoIpRefresh SET expires=UTC_TIMESTAMP()-INTERVAL 1 SECOND WHERE singleton=1")

    def test_failover_blocks_late_batches_and_publication(self):
        now = self.store.now().date()
        stale = self.store.claim('first', now)
        self.assertIsNone(self.store.claim('second', now))
        self.expire()
        with self.assertRaises(LeaseLost):
            self.store.renew(stale)
        owner = self.store.claim('second', now)
        self.assertGreater(owner, stale)
        with self.assertRaises(LeaseLost):
            self.store.publish(stale, now, {4: (stale, 1, 'x'), 6: (stale, 1, 'y')})
        with self.assertRaises(LeaseLost):
            self.store.release(stale)
        with self.assertRaises(LeaseLost):
            self.store.stage(stale, [])
        self.assertEqual(self.db.query('SELECT owner FROM GeoIpRefresh')[0]['owner'], 'second')
        self.assertEqual(self.db.query('SELECT * FROM GeoIpImport'), [])

    def test_ipv6_tls_failures_preserve_both_families_until_takeover(self):
        from io import BytesIO
        import ssl
        from unittest.mock import patch
        from bmgeoip.constants.DGeoIp import DGeoIp
        from test_geoip_source import FailedRead, record_error, zipped

        def archive(version):
            return BytesIO(zipped(csv_data(version, {'country': 'Updated'}),
                                  DGeoIp.MEMBER.format(version=version)))

        self.assertTrue(self.tick())
        original = self.lookup.status()
        self.db.execute('UPDATE GeoIpRefresh SET completed_slot=NULL WHERE singleton=1')
        self.source = GeoIpSource()
        failures = [archive(4), FailedRead(record_error()), FailedRead(record_error())]
        with self.assertLogs(level='WARNING'), \
                patch('bmgeoip.interface.GeoIpSource.urlopen', side_effect=failures) as opened:
            with self.assertRaises(ssl.SSLError):
                self.tick()
            self.assertFalse(self.tick())
            self.assertEqual(opened.call_count, 3)
        self.assertEqual(self.lookup.status(), original)
        for ip in ('8.8.8.8', '2606:4700::1'):
            self.assertEqual(self.lookup.lookup(ip)['results'][0]['country'], 'Canada')
        self.expire()
        retry = [archive(4), FailedRead(record_error()), archive(6)]
        with self.assertLogs(level='WARNING'), \
                patch('bmgeoip.interface.GeoIpSource.urlopen', side_effect=retry) as opened:
            self.assertTrue(refresh(self.store, self.source, 'standby', self.root, ZONE))
            self.assertEqual([c.args[0] for c in opened.call_args_list],
                             [DGeoIp.URL.format(version=v) for v in (4, 6, 6)])
            self.assertFalse(self.tick())
        for ip in ('8.8.8.8', '2606:4700::1'):
            self.assertEqual(self.lookup.lookup(ip)['results'][0]['country'], 'Updated')
        self.assertEqual(self.db.query('SELECT COUNT(*) AS n FROM GeoIpRows')[0]['n'], 2)

    def test_missing_lock_cannot_pass_as_standby(self):
        self.db.execute('DELETE FROM GeoIpRefresh')
        with self.assertRaisesRegex(RuntimeError, 'coordination row'):
            self.tick()

    def test_competing_connections(self):
        peer = self.settings
        if os.environ.get('BMGEOIP_TEST_PEER_ENV'):
            self.db.require_primary()
            peer = self.root / 'peer.env'
            data = DatabaseEnvironment.read(Path(os.environ['BMGEOIP_TEST_PEER_ENV']))
            data['DB_NAME'] = DatabaseEnvironment.read(self.settings)['DB_NAME']
            peer.write_text(''.join(f'{k}={v}\n' for k, v in data.items()))
        gate = Barrier(2, timeout=10)
        slot = due_slot(self.store.now(), ZONE)

        def claim(path):
            db = DbMgr(path, cluster=True)
            try:
                gate.wait()
                return RefreshDb(db).claim(path.name, slot)
            finally:
                db.close()

        with ThreadPoolExecutor(2) as pool:
            tokens = list(pool.map(claim, (peer, self.settings)))
        self.assertCountEqual(tokens, [None, 1])
        self.expire()
        standby = DbMgr(peer, cluster=True)
        self.addCleanup(standby.close)
        replacement = RefreshDb(standby)
        self.assertTrue(refresh(replacement, self.source, 'replacement', self.root, ZONE))
        self.assertEqual(self.db.query('SELECT epoch FROM GeoIpRefresh')[0]['epoch'], 2)
        self.assertEqual(self.lookup.lookup('8.8.8.8')['results'][0]['country'], 'Canada')
        self.assertFalse(self.tick())
        with self.assertRaises(LeaseLost):
            self.store.renew(1)

    def test_refresh_retains_last_good_data_and_skips_unchanged(self):
        with self.assertRaises(LookupError):
            self.lookup.status()
        self.assertTrue(self.tick())
        self.assertFalse(self.tick())
        original = self.lookup.status()
        for ip in ('8.8.8.8', '2606:4700::1'):
            self.assertEqual(self.lookup.lookup(ip)['results'][0]['country'], 'Canada')
        self.db.execute('UPDATE GeoIpRefresh SET completed_slot=NULL WHERE singleton=1')
        self.assertTrue(self.tick())
        self.assertEqual(self.lookup.status(), original)
        self.db.execute('UPDATE GeoIpRefresh SET completed_slot=NULL WHERE singleton=1')
        self.source.countries[4] = 'New'
        self.source.break_v6 = True
        with self.assertRaises(ValueError):
            self.tick()
        self.assertEqual(self.lookup.status(), original)
        self.assertEqual(self.lookup.lookup('8.8.8.8')['results'][0]['country'], 'Canada')
        self.expire()
        self.source.break_v6 = False
        self.assertTrue(self.tick())
        self.assertEqual(self.lookup.lookup('8.8.8.8')['results'][0]['country'], 'New')
        self.assertEqual(self.lookup.status()['families'][1], original['families'][1])
        self.assertEqual(self.db.query('SELECT COUNT(*) AS n FROM GeoIpRows')[0]['n'], 2)

    def test_lookup_service_uses_only_the_published_generation(self):
        from http.client import HTTPConnection
        from http.server import ThreadingHTTPServer
        from threading import Thread
        import json
        import zmq
        from bmgeoip.server.BMGeoIPHandler import BMGeoIPHandler
        from bmgeoip.server.LookupHandler import LookupHandler
        from bmgeoip.zmq.ZMQMsg import ZMQMsg
        from bmgeoip.zmq.ZMQServer import ZMQServer

        server = self.enterContext(ThreadingHTTPServer(('127.0.0.1', 0), BMGeoIPHandler))
        server.lookup_only = True
        server.lookup = self.lookup
        thread = Thread(target=server.serve_forever)
        thread.start()
        self.addCleanup(thread.join)
        self.addCleanup(server.shutdown)

        def request(path, status, method='GET'):
            client = HTTPConnection(*server.server_address, timeout=4)
            try:
                client.request(method, path)
                response = client.getresponse()
                self.assertEqual(response.status, status)
                return response.read()
            finally:
                client.close()

        request('/health', 200)
        with self.assertLogs(level='ERROR'):
            request('/ready', 503)
        request('/api/download-schedule', 405, 'POST')
        self.assertNotIn(b'download-schedule', request('/', 200))
        self.assertTrue(self.tick())
        request('/ready', 200)
        self.assertEqual(len(json.loads(request('/api/data-status', 200))['families']), 2)
        with ZMQServer('tcp://127.0.0.1:*', LookupHandler(self.lookup)) as worker, \
                zmq.Context() as context, context.socket(zmq.REQ) as sock:
            sock.setsockopt(zmq.LINGER, 0)
            sock.setsockopt(zmq.RCVTIMEO, 3000)
            sock.setsockopt(zmq.SNDTIMEO, 3000)
            sock.connect(worker.endpoint)
            for ip in ('8.8.8.8', '2606:4700::1'):
                result = json.loads(request('/api/lookup?ip=' + ip, 200))
                sock.send(ZMQMsg('test', 'lookup', 'bmgeoip', {'ip': ip}).to_json())
                self.assertEqual(ZMQMsg.from_json(sock.recv()).payload, {'status': 'ok', **result})

    def test_batched_lookup_uses_range_index(self):
        from ipaddress import ip_address
        from unittest.mock import patch
        from bmgeoip.interface.GeoIpDb import GeoIpDb

        original = self.source.download

        def download(version, destination, progress):
            original(version, destination, progress)
            if version == 4:
                with destination.open('ab') as stream:
                    for i in range(3000):
                        address = str(ip_address(0x0a000000 + i))
                        stream.write(csv_data(4, {'start_ip': address, 'end_ip': address}).split(b'\n', 1)[1])

        self.source.download = download
        self.assertTrue(self.tick())
        query = self.db.query
        plans = []

        def inspect(sql, params=()):
            if 'range_key IN' in sql:
                plans.extend(query('EXPLAIN ' + sql, params))
            return query(sql, params)

        with patch.object(self.db, 'query', side_effect=inspect):
            self.assertEqual(len(GeoIpDb.lookup(self.db, ip_address('10.0.0.3'))), 1)
        self.assertTrue(any(r['key'] == 'GeoIp_range' and r['type'] == 'range' for r in plans), plans)
