![CryoPG Bot & App Forge ULTRA](assets/forge-wave02.svg)

[**Launch local Studio**](docs/WAVE-02.md#run-locally) · [**App Forge SDK**](docs/APP-FORGE.md) · [**Masterclass DE/EN**](docs/MASTERCLASS.md) · [**Actions Studio**](botplugins/actions_studio.py) · [**CI evidence**](docs/WAVE-02.md)

| Module | Scope |
|---|---|
| Bot Catalog | 8 classic + 6 opt-in engineering rules |
| App Forge | Private read-only manifest and signed preview gateway |
| Local Studio | Loopback dashboard and webhook fixture receiver |
| Actions Studio | Fixed read-only workflow template |
| Plugin SDK | Trusted Python rule profiles; no remote imports |

`python3 -m botplugins.actions_studio` prints a workflow for review. The local development server is not production ingress; see [Wave 02](docs/WAVE-02.md). No GitHub writes or registrations are performed by the runtime.

## Classic triage (backward compatible)

[Try an issue](examples/issue.json) · [Review a PR](examples/pr.json) · [Masterclass DE / EN](docs/MASTERCLASS.md) · [Integration contract](docs/CONTRACT.md)

Preview labels before a maintainer applies them. Eight local rules explain each suggestion. No token, hosted model or runtime dependency is needed. The default rules keep titles and descriptions out of the report.

**Deutsch** · Prüfe Issues und Pull Requests lokal. Bereits vorhandene Labels werden übersprungen. Der Bot schreibt nichts auf GitHub.

## Quickstart

Run in the checkout with Python 3.11 or newer.

```sh
python3 -m botplugins list
python3 -m botplugins preview issues examples/issue.json --repo demo/project
python3 -m botplugins preview pull_request examples/pr.json --repo demo/project --disable large
python3 -m unittest discover -s tests -v
```

Issue #42 yields `bug` and `needs-info`. PR #43 yields `documentation` and `needs-review` with the size rule disabled. Repeat `--disable` to omit more rules. For an installed command, run `python3 -m pip install .` inside a virtual environment and use `github-bot-plugins`.

| Rule | Signal | Suggested label |
|---|---|---|
| bug | Bug marker, crash or Absturz | bug |
| feature | Feature marker or Wunsch | enhancement |
| docs | Documentation marker or README | documentation |
| dependencies | Bump or deps marker | dependencies |
| context | Description under 30 characters | needs-info |
| large | PR additions + deletions ≥ 500 | size/large |
| review | Open PR outside draft | needs-review |
| tests | PR without recognized testing keywords | needs-test-plan |

These are text heuristics. A testing keyword cannot establish that tests passed. Review suggestions before acting.

## GitHub Actions

Use the [composite action](action.yml) from a trusted checkout on Linux with Python 3.11+. The [integration guide](docs/CONTRACT.md) shows event filters and permissions. CI runs only the offline suite and fixtures. No webhook listener or automatic labeling is enabled.
