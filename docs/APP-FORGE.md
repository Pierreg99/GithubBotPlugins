# GitHub Bot & App Forge ULTRA — Wave 01

Status: source implementation; tests require execution. Existing v0.1 CLI and eight rules remain unchanged.

## Quickstart / Schnellstart

    python3 -m botplugins.appforge --name "Demo Forge" --homepage https://example.com --webhook https://example.com/hooks/github
    python3 -m unittest discover -s tests -v

The first command prints a private GitHub App manifest with read-only metadata, issue and PR permissions. It does NOT register an app, install one, obtain tokens, or host a webhook. Replace example URLs with infrastructure you control, review the manifest, and explicitly approve any actual registration.
Deutsch: Der Generator erstellt lediglich eine lokale App-Konfiguration. Keine Installation oder automatische Schreibrechte.

The Gateway API accepts raw request bytes, checks their size and HMAC, binds signed installation/repository IDs to trusted configuration, then calls the existing planning API. It performs no GitHub network calls. Exact body replay is blocked in a bounded process-local session. This is not durable replay protection: a restart resets history; distinct encodings are distinct bodies. A real service needs request deadlines, ingress limits, persistent replay records, secret rotation, and independently reviewed transport. No credentials in Git, logs or examples.

## 100-phase roadmap (ten bounded groups)

| Phases | Area | Gate |
|---|---|---|
| 01–10 | App manifest, gateway, identity, replay, fixtures | Offline regression, exact SHA CI |
| 11–20 | Issue/PR/release bot catalog, typed event contracts | deterministic plans |
| 21–30 | GitHub App auth, JWT, installation tokens, permission scopes | sandbox installation tests |
| 31–40 | Webhook service, queue, persistence, retry, audit | replay and overload tests |
| 41–50 | Action templates, workflow validation, release automation | isolated workflow tests |
| 51–60 | Plugin SDK, versioned registry, trusted extension loader | compatibility and isolation |
| 61–70 | Studio UI, dashboard, accessibility, configuration | UI and API integration |
| 71–80 | Repository analytics and review/maintenance workflows | scoped consent and dry run |
| 81–90 | Optional AI/MCP adapter, policy, budget and approvals | explicit opt-in, no default costs |
| 91–100 | Packaging, security review, DE/EN masterclass, release | signed evidence and human review |

Roadmap groups are proposed, not accepted individual phases. Registration, external writes, deployment, paid APIs, merges and permission escalation require separate review. No license was found at the checked base; do not redistribute third-party code or assume an open-source license. Master Orchestrator route: integration planning → bounded engineering → security/release review. No specialist runtime or MCP handshake was exercised.

## Evidence

Base: a599b358ec94a7b45a88e94762e61ef027bb287a. Source: local manifest and authenticated preview gateway, 12 new regression cases. CI and local execution must be verified separately. No app ID, deployment, or real webhook receipt exists in this wave.
