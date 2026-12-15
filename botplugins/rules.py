"""Rules consume normalized, immutable data. No external plugin loader."""
from dataclasses import dataclass
from typing import Callable


@dataclass(frozen=True)
class Context:
    event: str
    title: str
    body: str
    draft: bool
    churn: int | None
    labels: frozenset[str]


@dataclass(frozen=True)
class Rule:
    name: str
    label: str
    reason: str
    matches: Callable[[Context], bool]


def keywords(*terms):
    return lambda c: any(t in c.title for t in terms)


DEFAULTS = (
    Rule("bug", "bug", "Title suggests a defect",
         keywords("bug:", "[bug]", "crash", "fehler:", "absturz")),
    Rule("feature", "enhancement", "Title requests a feature",
         keywords("feat:", "feature:", "[feature]", "wunsch:")),
    Rule("docs", "documentation", "Title concerns documentation",
         keywords("docs:", "doku:", "readme", "documentation")),
    Rule("dependencies", "dependencies", "Title suggests a dependency update",
         keywords("bump ", "deps:", "update dependency")),
    Rule("context", "needs-info", "Description has fewer than 30 characters",
         lambda c: len(c.body) < 30),
    Rule("large", "size/large", "At least 500 added and deleted lines combined",
         lambda c: c.churn is not None and c.churn >= 500),
    Rule("review", "needs-review", "Pull request is ready for initial review",
         lambda c: c.event == "pull_request" and not c.draft),
    Rule("tests", "needs-test-plan", "Description lacks a testing section",
         lambda c: c.event == "pull_request" and not any(
             s in c.body for s in ("test plan", "testing", "testplan", "tests:", "getestet"))),
)
