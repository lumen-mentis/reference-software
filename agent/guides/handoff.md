# Handoff Protocol
## Abstract
Preserve reproducible, sanitized evidence for Codex, Claude Code and human successors.
## Contents
- Record format
- Resume
- References

## Record format
Write `agent/handoff/YYYYMMDD-HHMMSS-task-title.md` using Asia/Seoul local time and kebab-case title. Each completed or blocked task records:
- Title, Abstract, contents.
- User prompt (verbatim unless sensitive; redact and explain).
- Date/time, authorized repo/branch, Issue/PR, documentation pin, contract, stage, base/head SHA or N/A.
- Actions and changed files, owner/agent roles, rationale and result status.
- For stage-completion tasks: phase acceptance and human approval status, final merged main SHA (or pending), intended tag name, actual remote tag target if verified (or NOT CREATED), next-phase approval status. Never mark complete solely because a tag was proposed.
- Tests and evidence including commands and actual PASS/FAIL/NOT RUN, remote URLs, limitations.
- Decisions, blockers, next task and References.
Do not embed full conversations, tokens, passwords, personal/learning chat history, or private data in a public repository. Use redacted prompt where needed. Handoff is included in the work branch PR; if remote write is unauthorized, keep local and report.

## Resume
Read latest relevant handoff, actual remote/branch/state, Issue/PR and reviews. Validate pin and stale evidence before taking action. Report changed scope or blockers; continue only within authorization.

## References
- Locked `agent/guides/handoff.md`.
- [Workflow](workflow.md), [Phase and Tag Guide](phase-tags.md).
