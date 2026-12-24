# Phase Tag Workflow and First Basic Development Prompt

## Abstract
Persist the user's agreed Basic → Baseline → Extension development strategy, human-managed immutable completion tags and initial shared Codex/Claude Code development prompt in the existing Reference Software harness.

## Contents
- User prompt
- Scope and result
- Verification
- Next action
- References

## User prompt
> 좋다. 각 개발 단계와 Git Tag 관리 규칙을 하네스에도 반영하고, 최초 개발 프롬프트를 agent/prompt/에 추가하여 커밋 및 PR 진행하거라.
>
> and I set the main branch protection to the repositories(document, reference sw)

## Scope and result
- Repository: lumen-mentis/reference-software. Issue #3; branch docs/3-phase-tag-workflow; base main SHA 2e2721f17abbb6a36e8a940e42887c7076490581.
- Design authority: documentation v1.6 at 5cb7f6e8e8a4d41d1441230c941dbb005ae75af7; documentation.lock unchanged. Baseline contract v0.1.1; Extension v0.2 remains proposed.
- New phase/tag guide: agent/guides/phase-tags.md. Stage entry/exit, immutable annotated `basic`, `baseline`, `extension` tags, exact integrated main commit verification, reproduction, human-only tag operations and explicit next-stage authorization.
- New prompt: agent/prompt/01-basic-development.md; authorized Basic scope and issue/PR workflow, boundary, QA, handoff and human stage-tag procedure for both CLIs.
- Updated README, concise AGENTS/CLAUDE instructions, shared guides, three mirrored skills, issue/PR/contribution templates; no application code, tag changes, ruleset edits or merge.
- Observed both repositories' main branches protected using GitHub branch listings; individual protection settings/tag rules are not asserted. User-managed protection retained.
- State: ready for human review once scoped commit and PR verified. Do not start Basic until this PR is merged and the first prompt is authorized.

## Verification
| Check | Result |
|---|---|
| Source pin and main base SHA | PASS — verified current remote state; lock unchanged |
| main protected: documentation, reference-software | PASS — GitHub returned protected=true for both |
| Prior PR #2 merged / no open work at intake | PASS — main includes bootstrap and open Issue/PR lists empty |
| Entry point/skill parity, changed Markdown links and phase/tag guardrails | PASS — precommit checks |
| App tests, real AI, AWS | NOT RUN — outside harness scope |
| Tag creation, PR merge, changing protection | NOT PERFORMED — human-only |

## Next action
Verify work-branch commit and review PR diff. Independent human review and Merge; then deliver agent/prompt/01-basic-development.md to Codex or Claude Code. Stage tag creation remains pending actual implementation acceptance.

## References
- https://github.com/lumen-mentis/reference-software/issues/3
- https://github.com/lumen-mentis/documentation/tree/5cb7f6e8e8a4d41d1441230c941dbb005ae75af7
