# Wave 02 — evidence and next gates

Baseline main: 74edca96a725f54b74ec0360136a20b59e6b8161. PR #2 was already merged before this work. Run 49448178884, job 152214677794, checked out synthetic merge ba12ad9573c9cf762bc0b9aa2c5f133c7f6b0d13 (7828806 into a599b358). Logs: 36 tests OK (24 original + 12 App Forge), both CLI fixtures succeeded. Checkout Node 20 deprecation warning remains; no failed step. Do not equate this evidence with Wave 02 CI.

## Implemented source

- Catalog version 1: classic (8 rules unchanged), opt-in engineering (14), explicit trusted profile selection. No arbitrary extension imports.
- Actions Studio: fixed offline workflow generator, stdout only, pinned checkout, read-only permissions. Not a general YAML editor.
- Local Studio: WSGI server on loopback, dashboard and catalog GET, signed POST /webhook using the classic gateway. Bounded body, generic errors, no event body logging. No production transport, persistent queue, authentication tokens, or remote writes.
- 13 added regression methods; expected total 49; verify actual CI before acceptance.
- Existing app manifest API remains the SDK baseline.

## Run locally

    python3 -m botplugins.actions_studio
    python3 -m unittest discover -s tests -v
    WEBHOOK_SECRET=local-fixture-only python3 -m botplugins.local_studio --installation 7 --repository-id 8 --repo demo/project

Open http://127.0.0.1:8765/ in a local browser. Use only a disposable fixture secret, not production credentials. The server is single-threaded, lacks request deadlines and durable replay storage, and must not be exposed or tunneled. Local dashboard does not consume event data. No app is registered or installed.

## Master plan status

The 100-phase roadmap in APP-FORGE.md is grouped, not 100 individually accepted phases. Work in groups 01–20 and 41–70 is partial. Auth/JWT/installation token transport, durable ingress, generalized action editing, signed plugin packages, real UI browser testing, analytics, AI/MCP and release remain open. No autonomous background workers or paid APIs. Exact Wave 02 CI and human review are required before merge. No new phase marked fully accepted from source alone.

## Handoff

Owner: repository engineering; selected route: bounded integration and release review. Source: GithubBotPlugins baseline above. Public source/fixture data only. Authorization: feature branch and draft PR; no app registration, deployment, merge or spending. Host: GitHub remote verified for source changes and baseline CI; no independent runtime handshake. Next review: exact PR SHA, complete test logs and ingress threat model.
