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


## Wave 02 extension — 2026-12-16

Remote evidence: run [49736893074](https://github.com/Pierreg99/GithubBotPlugins/actions/runs/49736893074), job 153216034026, checked synthetic merge 223cfff2dcd9a2400adb56b0b5217ae64779adca of 3e53be88ba350fe02d4f0cabc01a4a60c5bf96e4 into 74edca96a725f54b74ec0360136a20b59e6b8161. Actual logs report 49 tests OK (36 baseline + 13 Wave 02) and both CLI fixtures. The Node 20 checkout warning persists. No failed steps. This evidence predates the durable replay extension.

### Local durable replay / Lokaler dauerhafter Replay-Schutz

    WEBHOOK_SECRET=local-fixture-only python3 -m botplugins.local_studio --installation 7 --repository-id 8 --repo demo/project --profile engineering --replay-db ./fixture-replay.sqlite --capacity 4096

Use a dedicated database in a trusted, access-restricted directory, with a consistent capacity across processes. Do not share across unrelated trust domains. The SQLite ledger admits exact body digests atomically with BEGIN IMMEDIATE. No raw payloads or credentials are stored. No automatic expiry; a full or unavailable store fails closed. Keep the database across restarts. A lost database, re-encoded body, or crash after admission but before response is not solved by this mechanism; this is not exactly-once processing or a durable work queue. The local server remains a development-only loopback fixture receiver, not production ingress. Gateway profile is operator-selected and never event-selected. Existing default behavior stays classic and in-memory.

**DE:** Starte die lokale Studio-Instanz mit einer Testdatenbank und dem Profil engineering. Sende einen gültig signierten Testevent zweimal und nach einem Neustart nochmals. Erwartet: planned, duplicate, duplicate. Keine echten Zugangsdaten einsetzen.

**EN:** Start the same local fixture studio with an engineering profile and a disposable database. Send the same signed fixture twice and again after restart. Expect planned, duplicate, duplicate. Do not use real credentials.

Nine new regression methods cover restart, concurrent connections, bounds, invalid signatures, profile selection, digest-only storage and failure behavior. Expected total: 58. Await actual CI for the new head; do not report expected counts as passed.

100-phase acceptance remains gated; no registration, token minting, production TLS/ingress, signed plugin loading, browser E2E, deployment, AI/MCP runtime or automatic merging was performed. The replay module is a partial implementation of the persistence group (31–40), not completion of that group.
