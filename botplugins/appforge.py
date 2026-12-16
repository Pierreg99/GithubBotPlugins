"""Offline GitHub App manifest and authenticated, read-only event gateway."""
import argparse
import hashlib
import json
import re
from threading import Lock
from urllib.parse import urlsplit

from .engine import ACTIONS, MAX_BYTES, parse, plan, verify
from .catalog import PROFILES

def https_url(value):
    if not isinstance(value, str) or any(c.isspace() or ord(c) < 32 for c in value):
        raise ValueError("invalid HTTPS URL")
    u = urlsplit(value)
    if (u.scheme != "https" or not u.hostname or u.username is not None
            or u.password is not None or u.fragment or u.query):
        raise ValueError("HTTPS URL without credentials, query or fragment required")
    _ = u.port
    return value

def manifest(name, homepage, webhook):
    if not isinstance(name, str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9 -]{0,33}", name):
        raise ValueError("invalid app name")
    return {"name": name, "url": https_url(homepage),
            "hook_attributes": {"url": https_url(webhook), "active": True},
            "public": False,
            "default_permissions": {"metadata": "read", "issues": "read",
                                    "pull_requests": "read"},
            "default_events": sorted(ACTIONS)}

def positive(value):
    return type(value) is int and 0 < value < 2**63

class Gateway:
    """Bounded preview gateway; no network or GitHub writes.

    A caller must supply raw bytes and a trusted configuration. The delivery
    header is not authenticated by GitHub's body HMAC, so dedup uses body digest.
    Capacity exhaustion fails closed. Default history is process-local; a
    trusted replay store can persist it. Profiles are trusted configuration.
    """
    def __init__(self, secret, allowed, capacity=4096, *, replay=None, profile="classic"):
        if type(secret) is not bytes or not secret:
            raise ValueError("secret required")
        if type(capacity) is not int or not 1 <= capacity <= 65536:
            raise ValueError("invalid capacity")
        if not isinstance(allowed, dict) or not allowed or len(allowed) > 1024:
            raise ValueError("installation allowlist required")
        self.allowed = {}
        for key, name in allowed.items():
            if (type(key) is not tuple or len(key) != 2 or not all(map(positive, key))
                    or not isinstance(name, str)
                    or not re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", name)):
                raise ValueError("invalid installation/repository binding")
            self.allowed[key] = name
        if not isinstance(profile, str) or profile not in PROFILES:
            raise ValueError("unknown trusted profile")
        if replay is not None and not callable(getattr(replay, "admit", None)):
            raise ValueError("invalid replay store")
        self._rules = tuple(PROFILES[profile])
        self._replay = replay
        self._secret = secret
        self._capacity = capacity
        self._seen = set()
        self._lock = Lock()

    def preview(self, event, raw, signature):
        if type(raw) is not bytes or len(raw) > MAX_BYTES:
            raise ValueError("invalid body")
        verify(raw, self._secret, signature)
        if type(event) is not str or event not in ACTIONS:
            raise ValueError("unsupported event")
        payload = parse(raw)
        if type(payload) is not dict:
            raise ValueError("invalid payload")
        installation, repo = payload.get("installation"), payload.get("repository")
        if type(installation) is not dict or type(repo) is not dict:
            raise PermissionError("missing installation/repository")
        key = (installation.get("id"), repo.get("id"))
        if not all(map(positive, key)):
            raise PermissionError("invalid identity")
        name = self.allowed.get(key)
        if name is None or repo.get("full_name") != name:
            raise PermissionError("repository not allowed")
        result = plan(event, payload, name, rules=self._rules)
        digest = hashlib.sha256(raw).digest()
        if self._replay is not None:
            if not self._replay.admit(digest):
                return {"mode": "preview", "status": "duplicate", "proposals": []}
            return {**result, "status": "planned"}
        with self._lock:
            if digest in self._seen:
                return {"mode": "preview", "status": "duplicate", "proposals": []}
            if len(self._seen) >= self._capacity:
                raise RuntimeError("session replay capacity exhausted")
            self._seen.add(digest)
        return {**result, "status": "planned"}

def main():
    parser = argparse.ArgumentParser(description="Generate a private, read-only GitHub App manifest")
    parser.add_argument("--name", required=True)
    parser.add_argument("--homepage", required=True)
    parser.add_argument("--webhook", required=True)
    args = parser.parse_args()
    try:
        result = manifest(args.name, args.homepage, args.webhook)
    except ValueError as exc:
        parser.error(str(exc))
    print(json.dumps(result, indent=2))

if __name__ == "__main__":
    main()
