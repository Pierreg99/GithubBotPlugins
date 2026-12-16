import io
import unittest
from wsgiref.util import setup_testing_defaults
from botplugins.appforge import Gateway
from botplugins.catalog import describe, preview
from botplugins.actions_studio import WORKFLOW
from botplugins.local_studio import application
from test_appforge import SECRET, body, sign

class Wave02(unittest.TestCase):
    def setUp(self):
        self.app = application(Gateway(SECRET, {(7, 8): "demo/project"}))

    def request(self, path="/webhook", method="POST", raw=None, **headers):
        raw = body() if raw is None else raw
        env = {}
        setup_testing_defaults(env)
        env.update(REQUEST_METHOD=method, PATH_INFO=path, CONTENT_LENGTH=str(len(raw)),
                   CONTENT_TYPE="application/json", HTTP_X_GITHUB_EVENT="issues",
                   HTTP_X_HUB_SIGNATURE_256=sign(raw))
        env["wsgi.input"] = io.BytesIO(raw)
        env.update(headers)
        result = []
        response = b"".join(self.app(env, lambda status, hdr: result.append((status, dict(hdr)))))
        return result[0][0], result[0][1], response

    def test_catalog(self):
        self.assertEqual(len(describe()["profiles"]["classic"]), 8)
        self.assertEqual(len(describe()["profiles"]["engineering"]), 14)

    def test_profile(self):
        import json
        payload = json.loads(body())
        payload["issue"]["title"] = "ci: fix build"
        report = preview("engineering", "issues", payload, "demo/project")
        self.assertIn("ci", {p["label"] for p in report["proposals"]})
        self.assertNotIn("ci", {p["label"] for p in preview("classic", "issues", payload, "demo/project")["proposals"]})

    def test_unknown_profile(self):
        with self.assertRaises(ValueError):
            preview("remote-code", "issues", {}, "demo/project")

    def test_action_template(self):
        self.assertIn("contents: read", WORKFLOW)
        self.assertNotIn("pull_request_target", WORKFLOW)
        self.assertIn("persist-credentials: false", WORKFLOW)

    def test_dashboard(self):
        status, headers, raw = self.request("/", "GET")
        self.assertEqual(status, "200 OK")
        self.assertIn(b"Forge Studio", raw)
        self.assertIn("no-store", headers["Cache-Control"])

    def test_catalog_http(self):
        self.assertEqual(self.request("/catalog", "GET")[0], "200 OK")

    def test_signed_webhook(self):
        self.assertIn(b'"status": "planned"', self.request()[2])
        self.assertIn(b'"status": "duplicate"', self.request()[2])

    def test_bad_signature(self):
        self.assertEqual(self.request(HTTP_X_HUB_SIGNATURE_256="bad")[0], "403 Forbidden")

    def test_size(self):
        self.assertEqual(self.request(CONTENT_LENGTH="1048577")[0], "413 Payload Too Large")

    def test_truncated(self):
        self.assertEqual(self.request(CONTENT_LENGTH="9999")[0], "400 Bad Request")

    def test_type(self):
        self.assertEqual(self.request(CONTENT_TYPE="text/plain")[0], "415 Unsupported Media Type")

    def test_route(self):
        self.assertEqual(self.request("/other")[0], "404 Not Found")

    def test_length(self):
        self.assertEqual(self.request(CONTENT_LENGTH="-1")[0], "400 Bad Request")
