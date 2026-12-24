# Architecture and Contract Rules
## Abstract
Preserve domain independence, API-first interfaces and library extraction boundaries. The locked system design is normative.
## Contents
- Module boundaries
- Phase rules
- Change control
- References

## Module boundaries
| Module | Responsibility | Must not depend on |
|---|---|---|
| core | Context, prompt assembly, profile validation, AI adapter/interface | FastAPI, DB, UI, Codyssey-specific text, AWS |
| backend | REST routers, DTO, auth/session/ownership, services, Repository, DB, logging, composition and actual Profile config | Frontend or UI source |
| frontend | Pages, routing, state, HTTP client, public Profile projection | Backend source, internal prompts, provider secrets |
| ui | Generic presentational components and props | API client, topic-specific rules, auth or DB |

Layered Modular Monolith; logical split first, physical extraction after approved stability gate. Route → Service → Repository/Core; dependencies point toward stable interfaces. No direct SQL in routers or external provider calls from browser.

## Phase rules
- Basic: general Profile. Baseline: codyssey Profile. Both use the same 7 HTTP operations, 3 tables and fixed last maximum 5 successful Q/A pairs. Use exact schema, error envelope, cookie, ownership, ordering and internal protocols in the locked original contract.
- Select one approved static Profile per deployment through CHATBOT_PROFILE. Validate at startup, fail invalid selection; no hot reload, request-based selection, role fields or extra endpoints merely for Profile. Server-only prompts never enter public metadata, bundle, logs or responses.
- Manager/Tutor is AI response policy, not authorization. Retain identical generic implementation/API/DB across Profile changes. Separate databases for distinct deployed topics unless migration is approved.
- Extension v0.2 is proposal, not active contract. Do not build rooms/projects/tags/admin settings until G3 completed, G4 approved and interface version agreed. Never mix versions. Phase transition also follows the verified completion tags and explicit authorization in the [Phase and Tag Guide](phase-tags.md).
- Use synthetic data; do not expose sessions, tokens, AI keys, user content or full prompts. Preserve SQLite constraints/foreign keys and transaction semantics. PostgreSQL migration is separately approved.

## Change control
Use the pinned documentation, not guessed fields or a convenient implementation. When conflicts arise, stop and describe affected requirements, consumers/tests and options. Design changes go through documentation PR first; after human merge, approve and update `documentation.lock` on a Reference Software PR with impact/regression tests.

## References
- Locked `docs/02-api-contract.md`, `docs/api-contracts/original/`, `docs/03-system-design.md`, `docs/04-aws-infrastructure.md`, `docs/09-repository-strategy.md`.
