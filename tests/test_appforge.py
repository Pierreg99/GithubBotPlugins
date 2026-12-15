import hashlib
import hmac
import json
import unittest
from concurrent.futures import ThreadPoolExecutor

from botplugins.appforge import Gateway, manifest
from botplugins.engine import MAX_BYTES

SECRET = b"fixture-only"

def body(**overrides):
    data = {"action": "opened", "installation": {"id": 7},
            "repository": {"id": 8, "full_name": "demo/project"},
            "issue": {"number": 42, "title": "Bug: crash", "body": "",
                      "state": "open", "labels": []}}
    data.update(overrides)
    return json.dumps(data).encode()

def sign(raw):
    return "sha256=" + hmac.new(SECRET, raw, hashlib.sha256).hexdigest()

class AppForgeTests(unittest.TestCase):
    def setUp(self):
        self.gateway = Gateway(SECRET, {(7, 8): "demo/project"}, capacity=2)

    def send(self, raw):
        return self.gateway.preview("issues", raw, sign(raw))

    def test_manifest(self):
        m = manifest("Demo Forge", "https://example.com", "https://example.com/hook")
        self.assertFalse(m["public"])
        self.assertEqual(set(m["default_permissions"].values()), {"read"})
        self.assertEqual(m["default_events"], ["issues", "pull_request"])

    def test_manifest_rejects_bad_urls(self):
        for url in ("http://example.com", "https://user:pass@example.com",
                    "https://example.com?token=secret", "https://example.com/#fragment"):
            with self.subTest(url=url), self.assertRaises(ValueError):
                manifest("Demo", "https://example.com", url)

    def test_preview(self):
        result = self.send(body())
        self.assertEqual(result["status"], "planned")
        self.assertIn("bug", {p["label"] for p in result["proposals"]})

    def test_wrong_signature(self):
        with self.assertRaises(PermissionError):
            self.gateway.preview("issues", body(), sign(b"other"))

    def test_repository_binding(self):
        with self.assertRaises(PermissionError):
            self.send(body(repository={"id": 8, "full_name": "other/project"}))

    def test_installation_binding(self):
        with self.assertRaises(PermissionError):
            self.send(body(installation={"id": 9}))

    def test_bool_id_rejected(self):
        with self.assertRaises(PermissionError):
            self.send(body(installation={"id": True}))

    def test_replay(self):
        raw = body()
        self.send(raw)
        self.assertEqual(self.send(raw), {"mode": "preview", "status": "duplicate", "proposals": []})

    def test_capacity(self):
        self.send(body())
        self.send(body(action="edited"))
        with self.assertRaises(RuntimeError):
            self.send(body(action="reopened"))

    def test_concurrent_replay(self):
        raw = body()
        with ThreadPoolExecutor(max_workers=4) as pool:
            statuses = list(pool.map(lambda _: self.send(raw)["status"], range(8)))
        self.assertEqual(statuses.count("planned"), 1)

    def test_oversized_body(self):
        with self.assertRaises(ValueError):
            self.gateway.preview("issues", b"x" * (MAX_BYTES + 1), "")

    def test_wrong_event(self):
        raw = body()
        with self.assertRaises(ValueError):
            self.gateway.preview("pull_request", raw, sign(raw))

if __name__ == "__main__":
    unittest.main()
