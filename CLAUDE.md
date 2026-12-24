# Lumen Reference Software — Agent instructions

- Read README, documentation.lock, relevant pinned design/contract, active Issue/PR and last handoff. Prepare the reference via `bash scripts/sync-documentation.sh`. Stop if the pin cannot be verified or requirements conflict.
- Implement only the user-authorized task in a scoped branch. Basic is domain-independent; Baseline uses static codyssey Profile, v0.1.1 fixed contract. Extension requires G3 and G4 approval.
- Preserve Core/Backend and UI/Frontend boundaries. Never hardcode Codyssey in generic logic, expose prompts/secrets, or silently change the contract.
- Use the [workflow](agent/guides/workflow.md), [architecture](agent/guides/architecture.md), [quality](agent/guides/quality.md), and [GitHub](agent/guides/github.md) guides. Remote writes only within explicit authorization.
- Follow [phase gates and tags](agent/guides/phase-tags.md). Humans alone create/push immutable completion tags (`basic`, `baseline`, `extension`) after verified main integration; next phase requires explicit authorization.
- No direct main push, PR approval, merge, auto-merge, tag mutations, protection bypass, force push, releases or production changes by agents.
- Verify changes and record the user prompt, work, evidence, failures and next steps in a timestamped [handoff](agent/guides/handoff.md). Do not claim tests not run.
- [Quick Start](agent/guides/quick-start.md) · [First Basic prompt](agent/prompt/01-basic-development.md) · [Design authority](documentation.lock).
