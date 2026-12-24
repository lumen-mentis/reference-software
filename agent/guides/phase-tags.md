# Phase Development and Git Tag Protocol

## Abstract
Stage gates and immutable annotated tags for the Lumen Reference Software. The pinned documentation remains the design authority; the tags identify accepted, integrated reference implementations rather than product releases or API versions.

## Contents
- Phases and gates
- Completion evidence
- Human-only tag procedure
- Reproduction and exceptions
- References

## Phases and gates

| Phase | Entry | Exit / acceptance | Tag |
|---|---|---|---|
| Basic | Explicit Basic request; verified documentation pin and scoped issue | Domain-independent Core, Backend, Frontend and UI; general Profile; v0.1.1 original contract (7 HTTP operations, 3 DB tables, fixed maximum 5 successful Q/A pairs); local run/demo, applicable unit/integration/contract/E2E checks and independent human acceptance | `basic` |
| Baseline | Basic acceptance and verified remote `basic` tag; explicit authorization | Same generic implementation and public/DB contracts; static codyssey Profile with Manager/Tutor response policy; general/codyssey regression, B7-1 required evidence and G3 human acceptance | `baseline` |
| Extension | Baseline acceptance and verified remote `baseline` tag; G3 completed, G4 approved, v0.2 contract/schema and scope agreed; explicit authorization | Approved generic multi-conversation, Project/Tag, admin context extension only; approved API/DB versions and migration/compatibility tests, integrated evidence and human acceptance (G5 where applicable) | `extension` |

- Baseline does not require rewriting Basic for Codyssey: adapt via approved static configuration/prompts; keep API/DB/core independent of topic. Manager/Tutor is AI response policy, not user authorization.
- v0.2 (27 operations/8 tables) is a proposal and is not an active contract until approved. Do not create Extension functionality, mix versions, or infer approval from tag presence.
- Existing QA and mission gates in the pinned docs apply. This guide adds Reference Software lifecycle identifiers, not a new API Contract, product version, or team submission gate.
- No phase transition merely from completing an Issue or PR. Confirm prior acceptance and remote tag, and obtain explicit authorization for the new phase.

## Completion evidence

1. Identify the phase-level acceptance issue and all contributing PRs, documentation pin, exact implementation candidate SHA, contract version and test scope.
2. Execute applicable deterministic and integration checks; record actual commands, results, environment, sanitized evidence and unexecuted checks. User-authorized live AI and independent human review cover quality that cannot be proven by a mock.
3. Provide integrated local run/demo instructions, known limitations, necessary data migration and rollback considerations, and stage acceptance verdict. Required checks pending or failing block completion; no fake pass.
4. Open the phase completion PR(s) and wait for human review and merge. The actual accepted integrated commit must be identified from merged PR(s) and verified on `origin/main`; a feature branch SHA after review is not automatically the final integrated SHA.
5. Humans create and push the tag only after completing the stage-level acceptance of that exact integrated commit. The agent records proposed tag, actual integrated SHA, approval evidence and verified remote tag if it exists in a handoff. A proposed tag or unmerged work is not DONE.

## Human-only tag procedure

| Tag | Meaning |
|---|---|
| `basic` | accepted general chatbot reference implementation |
| `baseline` | accepted Codyssey Profile reference implementation under v0.1.1 |
| `extension` | accepted, explicitly approved extension reference implementation |

Use annotated, immutable Git tags. No agent may create, push, move, delete or overwrite local/remote tags; no GitHub release or deployment is implied. A human maintainer performs the following on a clone of the **reference-software** repository after independent acceptance. Replace the sample SHA placeholder with the verified integrated commit, not an arbitrary latest HEAD.

```bash
git remote -v
git fetch origin main --tags
TAG=basic       # or baseline or extension, only for the completed phase
MERGED_SHA=REPLACE_WITH_VERIFIED_INTEGRATED_COMMIT_SHA
git cat-file -t "$MERGED_SHA"               # must report commit
git show --no-patch "$MERGED_SHA"
git merge-base --is-ancestor "$MERGED_SHA" origin/main && echo "PASS: integrated commit" || echo "STOP: not verified on origin/main"
git tag --list "$TAG"
git ls-remote --tags origin "refs/tags/$TAG" "refs/tags/$TAG^{}"
```

Proceed only if the selected repository, exact SHA, successful ancestry check, verified stage acceptance and both local/remote tag absence are confirmed. If the remote query fails or the tag already exists, stop. If it already identifies the accepted commit, record that result rather than creating it again.

```bash
git tag -a "$TAG" "$MERGED_SHA" -m "Complete $TAG reference implementation"
git push origin "refs/tags/$TAG"
git ls-remote --tags origin "refs/tags/$TAG" "refs/tags/$TAG^{}"
```

Confirm the peeled remote commit (`refs/tags/$TAG^{}`) equals MERGED_SHA. Record tag name, exact commit SHA, timestamp, acceptance evidence, merged PR links, documentation pin, contract version and human approval evidence. No tag is edited or reused. If a later fix is necessary, use a new reviewed commit and separately agreed revision identifier; preserve the original stage snapshot.

## Reproduction and exceptions

```bash
git fetch origin --tags
git tag -n
git show --no-patch "basic^{commit}"
git switch --detach basic
# Return to the development branch when finished:
git switch main
```

Repeat for `baseline` and `extension` after they exist. Read-only tag inspection is allowed to agents. A detached tag checkout is for reproduction, not development; use an authorized branch for changes. Git branch protection does not automatically enforce tag immutability; a human administrator may configure a tag ruleset for the three exact names. Do not automate release/merge or modify protections.

## References
- [Locked documentation](../../documentation.lock): docs/01-planning.md, docs/03-system-design.md, docs/05-collaboration.md, docs/06-test-quality-cicd.md, docs/09-repository-strategy.md.
- [Workflow](workflow.md), [GitHub guide](github.md), [Quality](quality.md), [Handoff](handoff.md).
- [Git tag manual](https://git-scm.com/docs/git-tag).
