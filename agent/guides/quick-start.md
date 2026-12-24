# Quick Start
## Abstract
Initialize a reproducible CLI development session without implementing features or granting new permissions.
## Contents
- Setup
- Start and finish prompts
- Phase completion
- References

## Setup
1. Clone the reference repository after the bootstrap PR is merged by a human.
2. Run `bash scripts/sync-documentation.sh`. Read the locked documentation locally under `.reference/documentation`, not mutable main.
3. Install/authenticate the official GitHub CLI separately if necessary. Run `gh auth status`, `gh api user --jq .login`, `git remote -v`, and `git status --short`. Never print credentials or use another account silently.
4. Open Codex with `codex` or Claude Code with `claude` in the repository root. Project skill support depends on the installed CLI version; if discovery is unavailable read the corresponding SKILL.md manually.
5. For the first development phase, deliver [01-basic-development.md](../prompt/01-basic-development.md) to the chosen CLI. Do not execute app work until the user authorizes the scope and an Issue is identified/agreed.

## Start and finish prompts
Start:
> Inspect the current repository, locked documentation, Issue #<number>, active PRs and handoffs. Map the requirements, contract, ownership, planned changes and tests. Report blockers and approval needs before acting. Do not implement beyond the authorized issue.

Finish:
> Verify the authorized changes against the pinned documentation and contract, including failure paths. Record evidence and limitations in a timestamped handoff. If authorized, commit to the issue branch, push it and open/update the PR. Do not approve or merge. For stage completion, report acceptance evidence and the human-only tag procedure; never create or push tags.

## Phase completion
After independent review, a human merges the validated phase work and verifies the exact integrated commit. The human then creates and pushes the corresponding annotated tag (`basic`, `baseline`, `extension`). Follow [the phase/tag procedure](phase-tags.md) and obtain explicit user authorization before starting the next phase.

## References
- [Shared workflow](workflow.md), [GitHub](github.md), [Quality](quality.md).
- [Design authority lock](../../documentation.lock).
