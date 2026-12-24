# Lumen Reference Software — Phase 1: Basic Development

## Abstract
Develop the executable Basic reference implementation of Lumen: a fully functional, domain-independent, web-based AI chatbot service. Use this prompt unchanged in Codex or Claude Code after the harness PR has been merged by a human. This phase excludes Codyssey-specific specialization, Extension, and production deployment.

## Contents
- Objective and preparation
- Development scope
- Architecture principles
- Agent collaboration
- GitHub workflow
- Testing and quality
- Phase completion and Git tags
- Handoff
- References

## 1. Objective and preparation

Repository: `lumen-mentis/reference-software`

Design authority: `lumen-mentis/documentation`, pinned by `documentation.lock`.

- Read AGENTS.md or CLAUDE.md, README.md, and relevant guides under agent/guides/.
- Synchronize and verify the pinned documentation using `bash scripts/sync-documentation.sh`.
- Review the original API Contract, B7-1 requirements, planning, system design, collaboration rules, quality plan and relevant handoff records.
- Inspect Git status, repository/remote/branch, open Issues and PRs, authorization and branch protection. Never overwrite another person's work.
- Establish a Basic implementation plan, WBS, module interfaces, dependencies and acceptance criteria. Identify or create the Basic Issue; avoid duplicate work.
- Report material unresolved choices or conflicts. Proceed with authorized, non-blocked implementation; seek human guidance rather than guessing unresolved contracts or spending/operating external resources.

## 2. Development scope

Implement **only Basic**:

- Domain-independent AI chatbot Core library.
- REST API backend using FastAPI.
- User registration, authentication, session management and authorization.
- Chat request/response processing, AI provider adapter, prompt/context handling.
- Persistent conversation history using SQLite.
- Error handling and structured, redacted logging.
- Web frontend and reusable UI components.
- Static general Profile and reliable startup configuration validation.
- Local development, integration and demonstration environment using Docker and NGINX.
- Appropriate tests, build/run instructions and relevant CI checks based on the pinned quality plan.

Preserve the original v0.1.1 API Contract: seven HTTP operations, three DB tables, fixed recent successful Q/A context maximum five pairs, required responses, cookie/security rules and internal interfaces. Read the exact original schemas; do not infer or redefine fields.

Use approved documentation as the source of truth. React + Vite is the preferred frontend proposal; confirm unresolved material design choices (including provider/model) before implementation. Implement the approved provider interface and an actual adapter as required; use a deterministic fake for automated tests. Do not perform paid or real AI calls without authorization and do not claim live integration is verified from fake responses.

Do not implement the codyssey Profile, Codyssey-specific logic, Manager/Tutor specialization, Extension, or unapproved API/DB changes during Basic. Do not configure cloud infrastructure or production deployment without separate authorization.

## 3. Architecture principles

Preserve logical module boundaries:

| Module | Responsibility |
|---|---|
| core/ | Domain-independent AI chatbot library |
| backend/ | FastAPI REST routes, validation, auth, services, DB repositories, configuration |
| frontend/ | Pages, routing, state, HTTP API client |
| ui/ | Reusable, topic/transport-independent UI components |
| tests/ | Unit, integration, contract, E2E |
| docker/ | Local Docker and NGINX configuration |

Use Configuration-driven + API-first + Modular Architecture. Backend depends on Core; Frontend depends on UI and integrates with Backend only through the approved REST interface. Do not hardcode subject-specific behavior or expose internal prompts, session tokens or provider secrets. Future Baseline specialization should be possible primarily by changing static Profile configuration/prompts while reusing the common implementation. Physical repository extraction is a separate decision.

## 4. Agent collaboration

Actively use specialized subagents when beneficial and supported by the CLI: architecture/API Contract, Core/AI, Backend/Database, Frontend/UI, independent QA/Integration.

The primary agent coordinates work, defines stable interfaces, assigns non-overlapping write paths, integrates results and verifies the final implementation. Do not delegate human approval, permission escalation or merge.

## 5. GitHub workflow

Follow the repository collaboration rules. Within the authorized Basic scope, you may:

- Create or reuse Basic Issues and scoped branches.
- Implement, test, commit and push work branches.
- Create and update pull requests and relevant Issue/PR comments.
- Report actual verification, known limitations and dependencies.

Do not push directly to main, approve PRs, merge PRs, enable auto-merge, modify protections, force-push, create/push/move/delete tags, publish releases, or deploy production resources. Use meaningful commits and issue-linked PRs; do not artificially inflate contribution counts. No automated merge. If multiple PRs are necessary, wait for the human-controlled integration where dependencies require it.

## 6. Testing and quality

Apply the pinned QA/QC plan throughout development. Begin with acceptance and contract criteria, implement vertical slices and tests, then verify integrated behavior.

Run unit, integration, original API Contract, system/E2E, and applicable lint/build/security checks. Cover auth/authorization and user data isolation; input validation; SQLite constraints, transactions, persistence and history; context rules; AI provider failure/timeout; redacted logging and prompt/secret confidentiality. Use synthetic fixtures and deterministic AI substitutes for automated tests.

Record exact commands, implementation/contract/documentation SHA, actual PASS/FAIL/NOT RUN, remaining limitations and reproducible sanitized evidence. Never claim unexecuted tests passed. Required unverified tests or failure paths block phase completion. Provide a clear local run and demo procedure.

## 7. Phase completion and Git tags

Follow agent/guides/phase-tags.md.

| Phase | Completion tag |
|---|---|
| Basic | `basic` |
| Baseline | `baseline` |
| Extension | `extension` |

All are annotated immutable stage references, separate from product release and API Contract versions. During this task, only Basic is authorized.

On Basic phase completion, consolidate acceptance criteria and test evidence, prepare the phase-completion PR for independent human review, and report the candidate SHA and any blockers. After a human merges and validates the exact integrated main commit, provide the human-only commands from the phase/tag guide to create/push the annotated `basic` tag at that SHA. Do not create or push it yourself. Do not create a completion tag for incomplete, unverified or unmerged work. Verify the remote tag only after the human pushes it.

Do not advance to Baseline until its prerequisites (Basic acceptance and tag) are verified and explicitly instructed. Extension additionally requires accepted Baseline, G3 and G4 approval.

## 8. Handoff

Record the user prompt, completed work, implementation decisions, exact tests and results, GitHub references, unresolved issues, phase/tag status, and next steps in `agent/handoff/YYYYMMDD-HHMMSS-basic-development.md`. Redact sensitive content. Stop at human review/Merge if required.

Begin by inspecting the repository and pinned documentation, then proceed with the authorized Basic development phase.

## References
- [README](../../README.md), [Design authority](../../documentation.lock)
- [Workflow](../guides/workflow.md), [Architecture](../guides/architecture.md), [Quality](../guides/quality.md), [GitHub](../guides/github.md), [Phase and Tag Guide](../guides/phase-tags.md), [Handoff](../guides/handoff.md)
