# Quality and Test Policy
## Abstract
Apply locked quality plan and evidence-based gates; never substitute an agent's judgment for human acceptance.
## Contents
- Test levels
- Automation and gates
- References

## Test levels
| Level | Minimum target |
|---|---|
| Unit | Pure Core/context/profile validation; service, auth and UI components; edge/failure cases |
| Integration | FastAPI + isolated SQLite + deterministic AI fake; transactions, cookie/session/ownership, errors, log redaction |
| Contract | All v0.1.1 operations and original JSON Schema, internal interface, valid/invalid requests, response/effect/status |
| System/E2E | Browser→same-origin HTTPS/API→DB; login/chat/history/logout, no secrets in client, Profile regression |
| Acceptance | R01–R07; actual AI usefulness/accuracy, accessibility/UX, deployment and recovery reviewed by humans |

- Basic: verify the general Profile, invalid config rejection, fixed max five successful pairs (not failures), prompt confidentiality, and user/DB isolation. Baseline: run the same generic behavior and contract checks in general and codyssey profiles, then evaluate Codyssey Manager/Tutor policy. Do not implement codyssey during Basic.
- Map evidence to locked requirements and PF01–PF10 / repository compatibility where applicable. Verify no mixed versions, no forbidden reverse dependencies. Exact mandatory steps come from docs; no fake pass.
- Use separate synthetic fixtures, temporary DB, deterministic AI fake; paid live AI, external infrastructure and production testing only with authorization.
- Plan CI lint/static checks/unit/integration/contract/build/E2E and security/secret checks, with aggregate gate after actual checks exist. No workflows or fake status checks at harness init.
- Human gate: review test adequacy, AI factual correctness and tutor quality, final UX, risks, independent review and Merge, release and rollback. G3 before G4 Extension decision.
- Record environment, exact commands, pinned spec and implementation SHA, test ID, actual PASS/FAIL/NOT RUN and sanitized evidence. Do not weaken tests to obtain green.
- Completion tags require applicable phase-level acceptance on the exact integrated main commit; a mocked AI run does not prove real-provider readiness. Required live/UX checks or unverified blocks remain pending until authorized human review. [Phase and Tag Guide](phase-tags.md).

## References
- Locked `docs/06-test-quality-cicd.md`, `docs/07-mission-traceability.md`, `docs/03-system-design.md`, original contract.
