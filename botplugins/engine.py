"""Local planning contract v1."""
import hashlib
import hmac
import json
import re

from .rules import Context, DEFAULTS

MAX_BYTES = 1_048_576
ACTIONS = {
    "issues": ("opened", "edited", "reopened"),
    "pull_request": ("opened", "edited", "reopened", "ready_for_review", "synchronize"),
}


def verify(raw, secret, signature):
    if not secret or not isinstance(signature, str) or not re.fullmatch(
            r"sha256=[0-9a-f]{64}", signature):
        raise PermissionError("missing or malformed authentication")
    expected = "sha256=" + hmac.digest(secret, raw, "sha256").hex()
    if not hmac.compare_digest(expected, signature):
        raise PermissionError("invalid signature")


def unique(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate key")
        result[key] = value
    return result


def reject(value):
    raise ValueError("invalid number")


def parse(raw):
    if len(raw) > MAX_BYTES:
        raise ValueError("input too large")
    return json.loads(raw.decode("utf-8"), object_pairs_hook=unique, parse_constant=reject)


def require(condition):
    if not condition:
        raise ValueError("invalid contract")


def count(n):
    return type(n) is int and 0 <= n < 2**63


def plan(event, payload, repository, *, disabled=(), rules=DEFAULTS):
    require(type(event) is str and event in ACTIONS and type(payload) is dict)
    require(type(repository) is str and re.fullmatch(r"[\w.-]+/[\w.-]+", repository, re.ASCII))
    repo = payload.get("repository")
    if type(repo) is not dict or repo.get("full_name") != repository:
        raise PermissionError("repository mismatch")
    action = payload.get("action")
    require(action in ACTIONS[event])
    is_pr = event == "pull_request"
    key = "pull_request" if is_pr else "issue"
    obj = payload.get(key)
    require(type(obj) is dict and obj.get("state") == "open")
    require(("issue" if is_pr else "pull_request") not in payload)
    require(is_pr or "pull_request" not in obj)
    number, title, body = obj.get("number"), obj.get("title"), obj.get("body")
    require(count(number) and number > 0)
    require(type(title) is str and title.strip() and len(title) <= 1024)
    require(body is None or type(body) is str and len(body) <= 65536)
    labels = obj.get("labels")
    require(type(labels) is list and len(labels) <= 1000)
    require(all(type(x) is dict and type(x.get("name")) is str for x in labels))
    draft, churn = False, None
    if is_pr:
        draft = obj.get("draft")
        require(type(draft) is bool)
        if "additions" in obj or "deletions" in obj:
            a, d = obj.get("additions"), obj.get("deletions")
            require(count(a) and count(d))
            churn = a + d
    ctx = Context(event, title.casefold(), (body or "").strip().casefold(),
                  draft, churn, frozenset(x["name"].casefold() for x in labels))
    rules = tuple(rules)
    names = {r.name for r in rules}
    disabled = set(disabled)
    require(len(names) == len(rules) <= 64 and disabled <= names)
    seen = set(ctx.labels)
    proposals = []
    for rule in rules:
        require(re.fullmatch(r"[a-z0-9_-]{1,48}", rule.name))
        require(re.fullmatch(r"[a-zA-Z0-9_./ -]{1,50}", rule.label))
        label = rule.label.casefold()
        if rule.name in disabled or label in seen or not rule.matches(ctx):
            continue
        seen.add(label)
        identity = [1, repository, number, "add_label", label]
        digest = hashlib.sha256(json.dumps(identity).encode()).hexdigest()
        proposals.append(dict(plugin=rule.name, label=rule.label,
                              reason=rule.reason, key=digest))
    return dict(version=1, mode="preview", repository=repository, number=number,
                event=event, action=action, proposals=proposals)
