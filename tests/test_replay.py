import hashlib
import json
import sqlite3
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from botplugins.appforge import Gateway
from botplugins.replay import SQLiteReplay
from test_appforge import SECRET, body, sign

class ReplayTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path = Path(self.tmp.name) / "replay.sqlite"
        self.store = SQLiteReplay(self.path, 2)

    def gateway(self, **kwargs):
        return Gateway(SECRET, {(7, 8): "demo/project"}, replay=self.store, **kwargs)

    def test_restart(self):
        raw = body()
        self.assertEqual(self.gateway().preview("issues", raw, sign(raw))["status"], "planned")
        self.store = SQLiteReplay(self.path, 2)
        self.assertEqual(self.gateway().preview("issues", raw, sign(raw))["status"], "duplicate")

    def test_concurrent_instances(self):
        digest = hashlib.sha256(b"same").digest()
        stores = [SQLiteReplay(self.path, 2) for _ in range(8)]
        with ThreadPoolExecutor(max_workers=4) as pool:
            result = list(pool.map(lambda s: s.admit(digest), stores))
        self.assertEqual(result.count(True), 1)

    def test_capacity(self):
        a, b, c = [hashlib.sha256(bytes([i])).digest() for i in range(3)]
        self.assertTrue(self.store.admit(a))
        self.assertTrue(self.store.admit(b))
        with self.assertRaises(RuntimeError):
            self.store.admit(c)
        self.assertFalse(self.store.admit(a))

    def test_invalid_signature_not_recorded(self):
        raw = body()
        with self.assertRaises(PermissionError):
            self.gateway().preview("issues", raw, "bad")
        self.assertEqual(self.gateway().preview("issues", raw, sign(raw))["status"], "planned")

    def test_profile(self):
        payload = json.loads(body())
        payload["issue"]["title"] = "ci: fix build"
        raw = json.dumps(payload).encode()
        report = self.gateway(profile="engineering").preview("issues", raw, sign(raw))
        self.assertIn("ci", {p["label"] for p in report["proposals"]})

    def test_unknown_profile(self):
        with self.assertRaises(ValueError):
            self.gateway(profile="untrusted")

    def test_no_payload_storage(self):
        raw = body()
        self.gateway().preview("issues", raw, sign(raw))
        with sqlite3.connect(self.path) as db:
            rows = db.execute("SELECT digest FROM replay").fetchall()
        self.assertEqual(rows, [(hashlib.sha256(raw).digest(),)])

    def test_database_failure_closed(self):
        self.path.unlink()
        self.path.mkdir()
        with self.assertRaises(RuntimeError):
            self.gateway().preview("issues", body(), sign(body()))

    def test_invalid_digest(self):
        with self.assertRaises(ValueError):
            self.store.admit(b"short")
