import hmac
import json
import os
from pathlib import Path
import subprocess
import sys
import unittest

from botplugins import DEFAULTS, MAX_BYTES, Rule, parse, plan

REPO = "demo/project"
ISSUE = Path("examples/issue.json").read_bytes()
PR = Path("examples/pr.json").read_bytes()


def labels(raw=ISSUE, **kwargs):
    event = "issues" if raw == ISSUE else "pull_request"
    data = parse(raw)
    data["issue" if event == "issues" else "pull_request"].update(kwargs)
    return [p["label"] for p in plan(event, data, REPO)["proposals"]]


def cli(*args, raw=ISSUE, **env):
    return subprocess.run([sys.executable, "-m", "botplugins", *args],
                          input=raw, capture_output=True,
                          env={**os.environ, "WEBHOOK_SECRET": "", "WEBHOOK_SIGNATURE": "", **env})


class Rules(unittest.TestCase):
    def test_issue(self):
        self.assertEqual(labels(), ["bug", "needs-info"])

    def test_pr(self):
        self.assertEqual(labels(PR), ["documentation", "size/large", "needs-review"])

    def test_features(self):
        self.assertEqual(labels(title="Wunsch: Export", body="x"*30), ["enhancement"])

    def test_dependencies(self):
        self.assertIn("dependencies", labels(PR, title="Bump pytest"))

    def test_draft(self):
        self.assertNotIn("needs-review", labels(PR, draft=True))

    def test_testing(self):
        self.assertIn("needs-test-plan", labels(PR, body=None))

    def test_boundary(self):
        self.assertNotIn("size/large", labels(PR, additions=479))

    def test_existing(self):
        self.assertEqual(labels(labels=[{"name": "BUG"}]), ["needs-info"])

    def test_stable(self):
        data = parse(ISSUE)
        before = plan("issues", data, REPO)
        self.assertEqual(before, plan("issues", data, REPO))
        data["action"] = "edited"
        self.assertEqual(before["proposals"], plan("issues", data, REPO)["proposals"])

    def test_extension(self):
        rules = DEFAULTS + (Rule("fallback", "BUG", "duplicate", lambda c: True),)
        self.assertEqual(len(plan("issues", parse(ISSUE), REPO, rules=rules)["proposals"]), 2)

    def test_duplicate_rule(self):
        with self.assertRaises(ValueError):
            plan("issues", parse(ISSUE), REPO, rules=DEFAULTS * 2)

    def test_disabled(self):
        self.assertEqual(plan("issues", parse(ISSUE), REPO, disabled=["bug", "context"])["proposals"], [])


class Contract(unittest.TestCase):
    def test_wrong_repository(self):
        with self.assertRaises(PermissionError):
            plan("issues", parse(ISSUE), "demo/other")

    def test_invalid_event(self):
        with self.assertRaises(ValueError):
            plan("push", parse(ISSUE), REPO)

    def test_invalid_action(self):
        with self.assertRaises(ValueError):
            plan("issues", parse(ISSUE) | {"action": "closed"}, REPO)

    def test_invalid_issue(self):
        for change in (dict(number=True), dict(labels=None), dict(body=[]),
                       dict(title=" "), dict(state="closed"), dict(pull_request={})):
            with self.subTest(change=change), self.assertRaises(ValueError):
                labels(**change)

    def test_invalid_pr(self):
        for change in (dict(draft=0), dict(additions=-1), dict(deletions=True)):
            with self.assertRaises(ValueError):
                labels(PR, **change)

    def test_invalid_json(self):
        for raw in (b'{"x":1,"x":2}', b'NaN', b'\xff', b' '*MAX_BYTES+b'1'):
            with self.assertRaises(ValueError):
                parse(raw)


class Command(unittest.TestCase):
    args = ("webhook", "issues", "-", "--repo", REPO)
    auth = dict(WEBHOOK_SECRET="fixture",
                WEBHOOK_SIGNATURE="sha256="+hmac.digest(b"fixture", ISSUE, "sha256").hex())

    def test_verified(self):
        result = cli(*self.args, **self.auth)
        self.assertEqual(result.returncode, 0)
        self.assertEqual(json.loads(result.stdout), plan("issues", parse(ISSUE), REPO))

    def test_missing_signature(self):
        self.assertEqual(cli(*self.args).returncode, 3)

    def test_modified_bytes(self):
        self.assertEqual(cli(*self.args, raw=ISSUE+b" ", **self.auth).returncode, 3)

    def test_unknown_rule(self):
        self.assertEqual(cli("preview", *self.args[1:], "--disable", "typo").returncode, 2)

    def test_no_echo(self):
        raw = ISSUE.replace(b"null", b'"private-value"')
        result = cli("preview", *self.args[1:], raw=raw)
        self.assertEqual(result.returncode, 0)
        self.assertNotIn(b"private-value", result.stdout + result.stderr)

    def test_list(self):
        self.assertEqual(len(cli("list").stdout.splitlines()), len(DEFAULTS))
