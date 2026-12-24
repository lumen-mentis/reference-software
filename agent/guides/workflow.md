# Reference Development Workflow
## Abstract
Define issue-scoped development, gate-based progression and accountable agent collaboration.
## Contents
- Intake and specification
- Implement and verify
- Phase completion
- Delegation and handoff
- References

## Intake and specification
1. Confirm repository is `lumen-mentis/reference-software`, current branch/SHA, clean or existing changes, Issue/PR, scope and authorization. Do not overwrite other work.
2. Prepare/verify the documentation pin. Read B7-1 and the relevant original schemas, planning, design, collaboration and test chapters. Requirement precedence: mandatory mission → approved decisions → pinned contract → design/quality → this harness. Conflicts require a decision issue; never improvise contract changes.
3. Identify R01–R07, API/DB/AI/UI/operation interfaces, stage, acceptance criteria, affected consumers, role A/B/C/D and test evidence. Check open issues/PRs for overlap. Plan before changes.
4. Document v1.6 proposals (including React + Vite, provider/model, release version and AWS choices) as proposals until approved. Basic and Baseline use v0.1.1; Extension is gated by G3/G4.

## Implement and verify
- Create a short-lived issue branch from reviewed main, only within authorized scope. Isolate work by feature; no unrelated refactors or code generation for a future stage.
- Start with acceptance/contract tests, then implement minimal vertical slices and negative cases. Maintain API-first compatibility and logical boundaries.
- Prefer deterministic mock AI during development and CI; live provider calls require explicit cost/privacy approval.
- Run quality checks for changed boundaries; record exact commands, commit, PASS/FAIL/NOT RUN, and reproducible evidence. Fix failures or mark BLOCKED/Draft.
- No automatic promotion of reference implementation to production, no release/tag mutation by agents or physical extraction without separate human decision.

## Phase completion
- Work only on the authorized phase; Basic → Baseline → Extension. The [phase and tag guide](phase-tags.md) defines entry, exit and immutable completion tags.
- Before a phase-completion PR, consolidate stage acceptance evidence and provide a candidate commit. After human review/Merge, verify the actual merged main SHA and report any remaining tests; the human maintainer creates/pushes the annotated phase tag only after acceptance.
- A stage is not complete merely because a feature PR is merged. The stage-level tag must match the verified integrated commit; do not advance until the prior stage tag, acceptance and new user authorization are confirmed. G3/G4 remain prerequisites for Extension.
- Never treat a tag as authorization to deploy, release, change the contract or start a later stage.

## Delegation and handoff
- Lead: scope, dependency graph, integration, evidence. Specialist roles: architecture/contract, core/AI, backend/API/DB, frontend/UI, independent QA.
- Delegate only when requested by the user or explicitly applicable instructions; give each agent disjoint writable paths, pinned SHA, acceptance and interface boundaries. Read-only reviews can run independently. Do not delegate permission escalation, merge or approval.
- Parent integrates and independently checks results, records meaningful decisions, unresolved items and next actions.
- Status: PLANNED, IN_PROGRESS, BLOCKED, READY_FOR_REVIEW, DONE (human acceptance/merge verified, where needed).

## References
- `.reference/documentation/docs/01-planning.md`, `05-collaboration.md`, `06-test-quality-cicd.md`, `09-repository-strategy.md` at [locked SHA](../../documentation.lock).
