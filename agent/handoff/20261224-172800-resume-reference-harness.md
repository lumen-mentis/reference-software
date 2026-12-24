# Resume Reference Harness Bootstrap
## Abstract
Resume the repository bootstrap after the owner authorizes narrowly scoped access to the existing ChatGPT Codex Connector. Prepare a single logical commit and PR for human review.
## Contents
- User prompt
- Scope and actions
- Verification
- Next steps
- References

## User prompt
> 진행해

Context: authorization to grant the existing ChatGPT GitHub integration write access to lumen-mentis/reference-software only and continue the harness setup.

## Scope and actions
- Repository: lumen-mentis/reference-software, public.
- Installed ChatGPT Codex Connector on Lumen Mentis with Only select repositories, exactly reference-software; installation configuration verified. Existing documentation remained public and was not granted write access.
- Created Issue #1 and branch chore/1-reference-harness from main at 25cd24bff1afa84648e641e02f870fa722acb36a.
- Design authority v1.6: documentation commit 5cb7f6e8e8a4d41d1441230c941dbb005ae75af7; v0.1.1 baseline, v0.2 proposed.
- Scope: README, locked design source helper, concise AGENTS/CLAUDE entrypoints, common guides, three mirrored skills per client, Issue/PR templates, contribution and ignores. No app or deployment code.
- State: prepared for review; commit/PR evidence confirmed separately in GitHub after this file is included. No approval or merge.

## Verification
| Check | Result |
|---|---|
| Public visibility and app selected scope | PASS |
| Issue and scoped base branch | PASS |
| Pinned design commit read from GitHub | PASS |
| Harness links, shell syntax and skill parity | PASS |
| Local synthetic Git pin validation, repeat and dirty refusal | PASS |
| Actual external clone | NOT RUN — environment certificate validation failed; no bypass |
| Application features, live AI, AWS deployment | NOT RUN — not in scope |

## Next steps
Create and verify work branch commit/PR, review against Issue #1, then independent human approval and merge. Before development, choose the first Basic Issue and confirm branch protection, actor permissions and pinned documentation access. Do not approve, merge, or deploy automatically. 
## References
- https://github.com/lumen-mentis/reference-software/issues/1
- https://github.com/lumen-mentis/documentation/tree/5cb7f6e8e8a4d41d1441230c941dbb005ae75af7
