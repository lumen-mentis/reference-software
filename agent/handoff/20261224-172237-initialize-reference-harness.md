# Initialize Reference Software Harness
## Abstract
Initialize the standalone Reference Software repository and portable CLI harness; pin the existing documentation as design authority. Repository creation and public visibility verified. Remote harness upload is blocked pending authorized GitHub integration write access.
## Contents
- User prompt
- Scope and actions
- Verification
- Decisions and next step
- References

## User prompt
> 좋다. Reference Software 개발을 위한 별도의 Repository와 Codex 및 Claude Code용 하네스를 구성하거라. 기존 documentation을 설계 정본으로 참조하도록 한다.

> Public으로 다 돌려

## Scope and actions
- Repository: lumen-mentis/reference-software (public, initialized README only on main); original documentation already public. No unrelated repos modified.
- Source v1.6 pin: 5cb7f6e8e8a4d41d1441230c941dbb005ae75af7; original contract v0.1.1. Extension v0.2 proposed, not approved.
- Authenticated human-owner browser created repo; visibility changed to public per user request and verified.
- Local harness: README, concise identical AGENTS.md/CLAUDE.md, documentation.lock, sync helper, shared guides, dual CLI skill wrappers, contribution templates, ignore rules. Implementation and deployment excluded.
- Remote issue/branch/PR: not created; GitHub integration Issue write refused (403), repository settings show no installed GitHub App. Await user authorization for narrow integration access. No permission or protection changes.
- State: BLOCKED for remote commit/PR; local harness ready for review.

## Verification
| Check | Result | Evidence |
|---|---|---|
| Repository visibility | PASS | GitHub repository metadata and UI confirm public |
| Documentation pin | PASS | main SHA from GitHub and required files read |
| Shell syntax | PASS | bash -n scripts/sync-documentation.sh |
| CLI parity | PASS | cmp AGENTS.md CLAUDE.md, three corresponding SKILL.md pairs |
| Pin checkout, repeat, dirty rejection and wrong URL | PASS | isolated synthetic git fixture with known commit |
| Actual clone from remote | NOT RUN | Git transport rejected environment certificate; no TLS bypass |
| Remote Issue/PR and app tests | NOT RUN | integration write blocked; application not implemented |

## Decisions and next step
- Explicitly separate implementation repository from documentation using a commit pin instead of duplicating or tracking latest. Local reference clone is ignored; treat it as read-only by policy.
- React + Vite remains a proposal; no feature code/implementation skeleton is present.
- After authorized access, create bootstrap Issue, create issue-scoped branch from main, commit this harness, open PR, and verify files. Human review and merge only. Configure and verify protection separately by human administrator.
- No secret or personal data in artifact.

## References
- https://github.com/lumen-mentis/reference-software
- https://github.com/lumen-mentis/documentation/tree/5cb7f6e8e8a4d41d1441230c941dbb005ae75af7
