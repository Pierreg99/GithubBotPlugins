# Roadmap — 100 proposed acceptance items

Baseline 4db985c51f72ba6d915b2c67697e4871b496da8a. Mapping created during this handover from existing grouped roadmap, source and CI logs. V = scoped offline behavior supported by existing successful tests; P = partial/source-only or broader acceptance missing; O = open/not run; B = blocked by separate authorization or external environment. V does not imply production readiness. Counts: 31 V, 5 P, 56 O, 8 B. The items are newly granularized, not historical phase IDs or a claim that the original grouped roadmap is complete.

### Core & security

| Phase | Deliverable | Status |
|---|---|---|
| 001 | Inventory and base SHA | V |
| 002 | Classic rule compatibility | V |
| 003 | Private app manifest generation | V |
| 004 | HTTPS manifest validation | V |
| 005 | Raw body HMAC verification | V |
| 006 | Installation ID binding | V |
| 007 | Repository ID and name binding | V |
| 008 | Bounded event parsing | V |
| 009 | In-memory replay | V |
| 010 | Offline baseline CI evidence | V |

### Bot catalog

| Phase | Deliverable | Status |
|---|---|---|
| 011 | Classic eight rules | V |
| 012 | Six engineering rules | V |
| 013 | Trusted profile selection | V |
| 014 | Stable label proposal keys | V |
| 015 | Duplicate label suppression | V |
| 016 | Release webhook contract | O |
| 017 | Review event contract | O |
| 018 | Check-run event contract | O |
| 019 | Issue lifecycle extensions | O |
| 020 | Cross-event fixture coverage | P |

### App authentication

| Phase | Deliverable | Status |
|---|---|---|
| 021 | JWT interface design | O |
| 022 | RSA signing with local key | O |
| 023 | JWT time-window validation | O |
| 024 | Installation token request contract | O |
| 025 | Mock HTTP transport | O |
| 026 | Token expiry and cache | O |
| 027 | Permission narrowing | O |
| 028 | Secret redaction | O |
| 029 | Error/rate-limit policy | O |
| 030 | Approved sandbox installation | B |

### Ingress and persistence

| Phase | Deliverable | Status |
|---|---|---|
| 031 | Loopback WSGI fixture receiver | V |
| 032 | SQLite digest replay ledger | V |
| 033 | Atomic concurrent admission | V |
| 034 | Restart replay test | V |
| 035 | Bounded storage and fail-closed tests | V |
| 036 | Durable event queue | O |
| 037 | Atomic queue plus replay transaction | O |
| 038 | Lease/retry/dead-letter state | O |
| 039 | Audit retention and privacy | O |
| 040 | Production TLS and ingress limits | B |

### Actions Studio

| Phase | Deliverable | Status |
|---|---|---|
| 041 | Read-only fixed workflow template | V |
| 042 | Pinned checkout and credential policy | P |
| 043 | PR and issue fixture smoke checks | V |
| 044 | Typed workflow model | O |
| 045 | Safe expression validation | O |
| 046 | Template catalog | O |
| 047 | Matrix and reusable workflow generation | O |
| 048 | Local YAML validation | O |
| 049 | Workflow security fixtures | O |
| 050 | Approved release workflow | B |

### Plugin SDK

| Phase | Deliverable | Status |
|---|---|---|
| 051 | Trusted Python rule interface | V |
| 052 | Versioned catalog description | V |
| 053 | Opt-in profiles | V |
| 054 | Versioned plugin manifest | O |
| 055 | Compatibility negotiation | O |
| 056 | Package integrity verification | O |
| 057 | Restricted execution boundary | O |
| 058 | Resource limits | O |
| 059 | Plugin lifecycle tests | O |
| 060 | SDK distribution | O |

### Forge Studio

| Phase | Deliverable | Status |
|---|---|---|
| 061 | Local catalog HTML | V |
| 062 | JSON catalog endpoint | V |
| 063 | Read-only security headers | V |
| 064 | Signed webhook response tests | V |
| 065 | Interactive event simulator | O |
| 066 | Queue and audit UI | O |
| 067 | Profile editor | O |
| 068 | Keyboard and accessibility review | O |
| 069 | Browser E2E | O |
| 070 | Production UI auth | B |

### Repository automation

| Phase | Deliverable | Status |
|---|---|---|
| 071 | Repository allowlist | V |
| 072 | Read-only label suggestions | V |
| 073 | Scoped read API | O |
| 074 | Pagination and rate limits | O |
| 075 | Release analysis | O |
| 076 | PR review planning | O |
| 077 | Repository health metrics | O |
| 078 | Multi-repository isolation | O |
| 079 | Human approval of write plans | O |
| 080 | Approved real write adapter | B |

### AI and MCP

| Phase | Deliverable | Status |
|---|---|---|
| 081 | Opt-in integration contract | O |
| 082 | Budget zero by default | O |
| 083 | Provider adapter | O |
| 084 | Deterministic fallback | O |
| 085 | MCP schema and tool allowlist | O |
| 086 | Local handshake fixture | O |
| 087 | Prompt injection boundaries | O |
| 088 | Agent handoff audit | O |
| 089 | Approved live MCP verification | B |
| 090 | Approved paid provider use | B |

### Delivery

| Phase | Deliverable | Status |
|---|---|---|
| 091 | Hypervisual README and SVG CTA source | P |
| 092 | DE/EN workshop source | P |
| 093 | Update evidence docs | P |
| 094 | Packaging smoke test | O |
| 095 | Dependency/license inventory | O |
| 096 | SBOM and security scan | O |
| 097 | Cross-platform regression | O |
| 098 | Reproducible release artifact | O |
| 099 | Release signature and provenance | O |
| 100 | Human release approval | B |

## Gate

For each new item attach a full source SHA, command, environment, actual result and artifact. No more than two development tasks. No unapproved costs, app registrations, deployments or merges. A blocked item remains blocked until its specific approval and evidence exist.
