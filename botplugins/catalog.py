"""Versioned, trusted in-process rule catalog; no dynamic code loading."""
from .rules import DEFAULTS, Rule, keywords
from .engine import plan

EXTRAS = (
    Rule("ci", "ci", "Title concerns CI or build automation", keywords("ci:", "build:")),
    Rule("i18n", "translation", "Title concerns localization", keywords("i18n:", "l10n:")),
    Rule("performance", "performance", "Title concerns performance", keywords("perf:", "performance:")),
    Rule("accessibility", "accessibility", "Title concerns accessibility", keywords("a11y:", "accessibility:")),
    Rule("refactor", "refactor", "Title concerns refactoring", keywords("refactor:")),
    Rule("release", "release", "Title concerns a release", keywords("release:")),
)
PROFILES = {"classic": DEFAULTS, "engineering": DEFAULTS + EXTRAS}

def describe():
    return {"version": 1, "profiles": {
        name: [{"id": rule.name, "label": rule.label, "reason": rule.reason}
               for rule in rules] for name, rules in PROFILES.items()}}

def preview(profile, event, payload, repo, *, disabled=()):
    if not isinstance(profile, str) or profile not in PROFILES:
        raise ValueError("unknown trusted profile")
    return plan(event, payload, repo, rules=PROFILES[profile], disabled=disabled)
