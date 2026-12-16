# ASTRA handover — GitHub Bot & App Forge ULTRA

Date: 2026-12-16. Target repository: Pierreg99/GithubBotPlugins. Baseline main: 4db985c51f72ba6d915b2c67697e4871b496da8a. PR #3 merged externally before this handover, at 2026-12-16T07:51:44Z. No open PRs returned at audit. This is a documentation-only delivery, not a runtime release.

## Evidence / Nachweise

| Scope | Commit | Run | Result |
|---|---|---|---|
| Wave 01 | 7828806f17e7a5f6bceb37bd662faa7d82d3594c | [49448178884](https://github.com/Pierreg99/GithubBotPlugins/actions/runs/49448178884) | 36 tests + 2 CLI fixtures |
| Wave 02 | 3e53be88ba350fe02d4f0cabc01a4a60c5bf96e4 | [49736893074](https://github.com/Pierreg99/GithubBotPlugins/actions/runs/49736893074) | 49 tests + 2 CLI fixtures |
| Wave 02 extension | 2557b258625c67785089903b532047f662373f9e | [49737493186](https://github.com/Pierreg99/GithubBotPlugins/actions/runs/49737493186) | 58 tests + 2 CLI fixtures; job 153217997538, synthetic merge 9164882 |
| Main push | 4db985c51f72ba6d915b2c67697e4871b496da8a | [49747620461](https://github.com/Pierreg99/GithubBotPlugins/actions/runs/49747620461) | 58 tests + 2 CLI fixtures; job 153250970716 |

Actual logs and successful steps checked. Main CI 58 tests in 0.289s. Checkout action Node 20 deprecation warning remains; not a failed step. No browser E2E or real GitHub App runtime tested. No local execution claimed in this handover.

## Progress and critical path

58 tests = 24 original + 12 App Forge + 13 Studio + 9 replay. 14 catalog rules; 8 classic unchanged. Private manifest, HMAC, trusted installation/repository binding, WSGI loopback fixture server, SQLite replay, fixed read-only Actions template, local dashboard, SVG/README and DE/EN workshop exist. Replay is exact-body only; not a durable queue or exactly-once processing. Production ingress, real tokens, app registration, remote writes and external MCP are not enabled.

Proposed dependency DAG: baseline and CI -> JWT + mock transport -> token cache and permission boundary -> durable queue/replay atomicity -> audit and ingress hardening -> Studio/SDK/Actions -> integration tests -> release review. Catalog extensions can proceed independently only within max two active engineering tasks. Start with one task per wave. No external costs, no registrations, no deployments, no auto-merge.

| Wave | Owner role | Scope | Acceptance and rollback |
|---|---|---|---|
| 03A | App SDK engineer | JWT and mocked installation transport | Local fixture keys, expiry/signature tests, no outbound calls; revert wave commit |
| 03B | Persistence engineer | Atomic queue + digest ledger, leases and retry | Crash/restart and concurrency fixtures; preserve old DB, migration rollback tested |
| 04 | Security/CI engineer | Redaction, ingress limits, checkout pin review | Exact-SHA regression, negative fixtures, no real credential; keep prior pin if incompatible |
| 05 | Studio/SDK engineer | Catalog, typed manifests, dashboard, Actions templates | Offline UI/API tests; no untrusted plugin execution |
| 06 | Release reviewer | Browser E2E, SBOM, packaging, DE/EN documentation | Evidence and human approval; no production launch |

Each wave: one branch/Draft PR, 58 historical tests retained, new positive and negative tests, no paid calls, no blind retries. Stop after one failed repair attempt until root cause is documented. Estimates are scope units (one bounded wave), not elapsed-time promises. Real app installation or external deployment requires separate authorization. Security reviewer is a role, not an active external agent.

## Handoff / Übergabe

Astra delivery planner and Codex handoff skill used; only GitHub connector was actually invoked for repository operations. The companion Codex task is a read-only review proposal for the Codex-Environment checkout, not a live job. Its target SHA is independent of this project. A receiving operator must validate the task against that checkout and independently inspect this baseline. No other repository was modified. Use the individual [roadmap](ROADMAP-100.md) as proposed acceptance inventory; do not treat source-only work as complete.
