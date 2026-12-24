# Basic Development — Reference Implementation (Issue #5)

## Abstract
First Basic-phase implementation of the Lumen Reference Software: domain-independent Core library, FastAPI backend implementing the original v0.1.1 contract (7 HTTP operations, 3 SQLite tables, max 5 successful Q/A pairs), reusable UI library and React SPA, general Profile, local Docker/NGINX environment, tests and CI. Verified locally with the deterministic fake AI. Live AI, Docker execution, HTTPS deployment and human acceptance are pending; no tag exists.

## Contents
- User prompt
- Context and authorization
- Decisions
- Work and changed files
- Agent roles
- Verification
- Review findings and resolution
- Phase / tag status
- Limitations and open items
- Next steps
- References

## User prompt
> Read and execute the development prompt in agent/prompt/01-basic-development.md.

## Context and authorization
| Item | Value |
|---|---|
| Date/time | 2026-12-24 (Asia/Seoul) |
| Repository / branch | lumen-mentis/reference-software, `feature/5-basic-reference-implementation` |
| Base | `main` @ e1e02a28a701576fd3ec673d749f9f0a77660e04 |
| Issue / PR | #5 (created this task); PR #6 (draft → ready for review) |
| Documentation pin | lumen-mentis/documentation @ 5cb7f6e8e8a4d41d1441230c941dbb005ae75af7 (v1.6), verified with `scripts/sync-documentation.sh` |
| Contract | original v0.1.1 (vendored byte-identical to the manifest in `backend/contracts/v0.1.1/`) |
| Stage | Basic only. No codyssey Profile, Manager/Tutor, Extension or cloud work |
| Authorization | Basic prompt: Issue/branch/commit/push/PR within scope. No merge, approval, tag, release or deploy |

## Decisions
Confirmed by the user during this task (recorded in Issue #5):
- **D04 (partial):** the real adapter targets Anthropic Claude through the official `anthropic` Python SDK (2.25.0). The model is server-configured with `AI_MODEL`, and `.env.example` proposes `claude-opus-5-5`. The adapter uses the server-side refusal fallback beta (`fallbacks="default"`, switchable with `AI_REFUSAL_FALLBACK`), `output_config.effort` (`AI_EFFORT`, default medium) and `max_retries=0`, so that `AI_TIMEOUT_SECONDS` bounds the call. No temperature is sent. The final model, budget and cost policy are still for the team to approve.
- **D02:** React + Vite + TypeScript.
- **D05 (partial):** a POST with a missing or non-allowlisted `Origin` → 403 `FORBIDDEN`.

Implementation choices (proposals for team review):
- stdlib `sqlite3` with STRICT tables and DB-level CHECK/FK/UNIQUE constraints (D03 allows the standard module). One short connection per operation, so no transaction is held during the AI call. Default rollback journal; WAL not enabled.
- Argon2id (`argon2-cffi`). The session token is `secrets.token_urlsafe(32)` and only its SHA-256 is stored. A dummy-hash verify for unknown users keeps login timing uniform.
- 400 vs 422 (D06): malformed JSON → 400 `BAD_REQUEST`; schema/type/length failures → 422 `VALIDATION_ERROR`. NUL or lone-surrogate questions → 422.
- `ChatHistoryQuery` `additionalProperties:false` is applied to query strings: unknown or duplicate params → 422.
- Unknown paths/methods (outside the contract) → 404/405 with the standard envelope and code `BAD_REQUEST`. The contract has no not-found code (judgement call).
- `CHATBOT_PROFILE` is required, the allowlist is `[general]` for Basic, and `default_window` must be 5. Config is server-only in `backend/config/`. The public projection is `frontend/src/generated/public-profile.json`, generated and checked by `python -m app.tools.export_public_profile`.
- The Python package name `chatbot_core` follows the design proposal; final names need approval.
- `AI_TIMEOUT_SECONDS` is capped at 80 s, below NGINX `proxy_read_timeout` 90 s.

## Work and changed files
- `core/`: `chatbot_core` (context, profile loader, engine, errors, providers: base/fake/anthropic). No FastAPI/DB/backend/topic imports.
- `backend/`: `app/` (bootstrap: settings, logging, middleware, composition; domain; repositories; services; routers; schemas; tools), `config/` (application.yaml, general profile + system prompt), `contracts/v0.1.1/` (original snapshot + manifest), `requirements.lock`.
- `ui/`, `frontend/`, root `package.json`/`package-lock.json` (npm workspaces).
- `tests/`: core, backend, contract, system (real uvicorn), e2e (Playwright).
- `docker/`: backend/web Dockerfiles, `nginx/default.conf`, `compose.yaml`; `.env.example`, `.dockerignore`.
- `.github/workflows/ci.yml`: python, frontend, e2e, docker build+smoke, aggregate `ci-gate`.
- `README.md`: status, local run/demo, verification commands, environment variables.

## Agent roles
- Primary (Claude Code): requirements/contract mapping, Core, Backend/DB, tests, Docker/CI, integration, handoff.
- Frontend/UI subagent: `ui/`, `frontend/` and the root npm files only (disjoint write scope). Its results were re-run by the primary agent.
- Independent QA subagent (read-only): contract/security review. Findings and resolutions are below.

## Verification
Environment: macOS (Darwin 27.2), Python 3.12.8, SQLite 3.54.0, Node 20.18.0, npm 10, Google Chrome (local).

| Check | Command | Result |
|---|---|---|
| Documentation pin | `bash scripts/sync-documentation.sh` | PASS (5cb7f6e…) |
| Python lint | `.venv/bin/ruff check .` | PASS |
| Python tests: unit, integration, contract, system | `.venv/bin/python -m pytest -q` | PASS: 285 passed, 1 skipped (live AI, opt-in) |
| Fresh install from lock | new venv, `pip install -r backend/requirements.lock` + `--no-deps -e core -e backend`, `pip check`, pytest | PASS (269/269 before the review fixes; the suite then grew to 285 on the main venv) |
| Profile projection consistency (PF06) | `python -m app.tools.export_public_profile --profile general --check …` | PASS |
| Frontend | `npm ci && npm run lint && npm run typecheck && npm test && npm run build` | PASS (ui 37 tests, frontend 63 tests) |
| Browser E2E (SYS01/UI01-03, XSS, HttpOnly) | `npm run test:e2e` (Chrome → vite preview → uvicorn → temp SQLite, fake AI) | PASS: 2 tests |
| Documented dev procedure (DEP03 partial) | `.env.example` → uvicorn → health/register via curl | PASS |
| Docker compose build/run, NGINX same-origin | `docker compose -f docker/compose.yaml up --build -d --wait` + curl smoke | **NOT RUN locally** (Docker not installed). **PASS in CI** `docker` job (https://github.com/lumen-mentis/reference-software/actions/runs/51565756924): health via NGINX, SPA fallback, POST without Origin → 403, register with Origin → success, backend port 8000 not published |
| CI workflow on GitHub | PR #6 | First run FAIL (workflow path bug in the profile `--check` step; fixed in `ci: fix public profile check path`). Re-run PASS: python, frontend, e2e (chromium), docker, ci-gate (https://github.com/lumen-mentis/reference-software/actions/runs/51565756924) |
| Live Anthropic call | `RUN_LIVE_AI=1 pytest -m live_ai` | **NOT RUN** (needs a key, cost approval and explicit authorization) |
| HTTPS / Secure cookie end-to-end, AWS, external URL (R06, DEP01/02) | — | **NOT RUN** (out of Basic scope / unauthorized) |
| Performance, backup/restore, accessibility audit, AI quality (PF08) | — | NOT RUN; human acceptance |

Test ID coverage (automated, fake AI): AUTH01–06, CHAT01–04, DB01–05 (DB05 via a real server restart on the same file), HIST01–03, ERR01–05, LOG01–03, SEC01–05 (SEC02 secure flag as a header check; HTTPS not run), PF01–PF07 within Basic scope (PF04/PF07 general only), RP01–RP04 (RP04 via the CI docker job; HTTPS not covered).

## Review findings and resolution
Independent review: no high-severity findings. Resolved in this branch:
- M1: a NUL or lone-surrogate question passed validation and then failed at DB save (500). It is now rejected with 422 before the AI call. Invalid AI answers → 502 `AI_API_ERROR`. Encoding errors map to `DatabaseError`.
- L1: `limit=5\n` was accepted; the parser now uses `fullmatch`.
- L2: validation messages echoed client-supplied keys; they now echo only contract field names.
- L4: default ports in `APP_ORIGIN` are normalized.
- L5: NGINX index.html now repeats all security headers.
- L6: the AI timeout is capped below the proxy timeout.
- L7: settings errors now log `startup_failed`, with variable names only.
- Tightened 4 weak tests (contract `{}` case, prompt-text log check, beta vs standard endpoint, the exact 401).

Kept as documented judgement calls: L3 (404/405 with code BAD_REQUEST); 413/504 from NGINX are HTML, not the envelope; unauthenticated + malformed JSON → 400 (FastAPI parses the body first); Anthropic 529 → 502; a `max_tokens`-truncated answer is accepted; earlier sessions are kept on login; per-user chat requests are not serialized (needs approval, docs/03 §2.5).

## Phase / tag status
- Phase acceptance: **NOT ACCEPTED**. Pending CI, Docker run, the live-AI decision and independent human review.
- Final merged main SHA: pending (no merge by agents).
- Intended tag: `basic`. Remote tag: **NOT CREATED**. Humans only, after merge and verification of the exact integrated commit (agent/guides/phase-tags.md).
- Next-phase (Baseline) approval: not granted; not started.

## Limitations and open items
- Real-provider behaviour (latency, refusals, error bodies, model choice, cost) is unverified; a fake run does not prove live integration.
- Local demo is HTTP; production needs TLS termination, `COOKIE_SECURE=true` and an https `APP_ORIGIN`.
- Node 20.18 locally pins Vite 6 / ESLint 9 (newer majors need ≥20.19); CI and Docker use Node 22.
- GitHub Actions are pinned by major tag, not commit SHA (supply-chain hardening is a follow-up).
- No rate limiting, request-size envelope, or session cleanup job (not in v0.1.1; would need contract/ops decisions).

## Next steps
1. Human: review PR #6 and CI results (`ci-gate` green), and optionally run the Docker demo locally per README.
2. Team: decide the D04 model/budget; if authorized, run `RUN_LIVE_AI=1` smoke with a non-production key and record the result.
3. Human: independent review → merge → verify the integrated main SHA → create/push the annotated `basic` tag with the human-only commands in agent/guides/phase-tags.md.
4. Only after the `basic` tag is verified and explicitly authorized: Baseline (codyssey Profile).

## References
- Issue: https://github.com/lumen-mentis/reference-software/issues/5
- Design authority: https://github.com/lumen-mentis/documentation/tree/5cb7f6e8e8a4d41d1441230c941dbb005ae75af7
- agent/prompt/01-basic-development.md, agent/guides/phase-tags.md, agent/guides/quality.md
