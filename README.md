# Lumen — Reference Software

*Illuminate the Mind, Enlighten the World.*

## Abstract
Lumen의 실행 가능한 참조 구현을 개발하는 저장소. [lumen-mentis/documentation](https://github.com/lumen-mentis/documentation)은 기획·설계·계약·품질의 정본이다. Reference Software는 Basic → Baseline → 승인된 Extension 순으로 해당 요구사항을 구현 및 검증하며, 향후 독립 Core/Backend/Frontend/UI 저장소로 옮길 수 있는 논리적 경계를 유지한다. 기존 문서 버전 v1.6과 Contract v0.1.1을 출발 기준으로 고정한다. 현재 상태는 **Basic 구현 검토 단계**이다(Issue #5). 주제 독립 Core·Backend·Frontend/UI, general Profile, v0.1.1의 7 HTTP API·3 tables가 구현되었고 결정적 Fake AI로 검증되었다. 실제 AI 호출, Docker 실행, 클라우드 배포와 인간 인수는 아직 완료되지 않았으며 `basic` Tag는 생성되지 않았다.

## 목차
- 설계 정본
- 개발 방향
- 단계 완료 및 Git Tag
- Repository 경계
- 로컬 실행 및 데모
- CLI 시작
- 협업 및 품질
- References

## 설계 정본
문서 저장소의 고정 커밋: [v1.6 기준 5cb7f6e](https://github.com/lumen-mentis/documentation/tree/5cb7f6e8e8a4d41d1441230c941dbb005ae75af7).
[documentation.lock](documentation.lock)이 구현 기준 SHA를 기록한다. `bash scripts/sync-documentation.sh`로 로컬 읽기 전용 참조를 준비한다. 자동 업데이트·문서 수정 금지. 변경은 documentation의 승인·병합 SHA에 대해 별도 Reference Software PR로 반영한다.

| 기준 | 고정 참조 |
|---|---|
| B7-1 | [미션지](https://github.com/lumen-mentis/documentation/blob/5cb7f6e8e8a4d41d1441230c941dbb005ae75af7/docs/references/missions/B7-1.pdf) |
| 기획 | [01-planning](https://github.com/lumen-mentis/documentation/blob/5cb7f6e8e8a4d41d1441230c941dbb005ae75af7/docs/01-planning.md) |
| API | [02-api-contract](https://github.com/lumen-mentis/documentation/blob/5cb7f6e8e8a4d41d1441230c941dbb005ae75af7/docs/02-api-contract.md), [원본 계약](https://github.com/lumen-mentis/documentation/tree/5cb7f6e8e8a4d41d1441230c941dbb005ae75af7/docs/api-contracts/original) |
| 설계 | [03-system-design](https://github.com/lumen-mentis/documentation/blob/5cb7f6e8e8a4d41d1441230c941dbb005ae75af7/docs/03-system-design.md) |
| 인프라·협업·품질 | [04–06 문서](https://github.com/lumen-mentis/documentation/tree/5cb7f6e8e8a4d41d1441230c941dbb005ae75af7/docs) |

## 개발 방향
| 단계 | 범위 | Gate | 완료 Git Tag |
|---|---|---|---|
| Basic | 주제 독립 인증·REST API·DB·AI·대화 이력·예외·로깅, general Profile; v0.1.1의 7 HTTP API·3 tables | 공통 기능과 계약 검증 및 인간 인수 | `basic` |
| Baseline v0.1.1 | 동일 코드에 codyssey Profile, Manager/Tutor 정책, 최근 성공 Q/A 최대 5쌍 | G3 필수 검증 및 인간 인수 | `baseline` |
| Extension v0.2 제안 | 다중 대화방·Project·Tag·관리자 문맥 설정, 제안 27 operations·8 tables | G3 완료, G4 착수 승인 및 확장 인수 | `extension` |

## 단계 완료 및 Git Tag
- 각 Tag는 해당 단계의 검증·인수 후 `main`에 반영된 정확한 Commit을 가리키는 고정 참조이다. Annotated Tag를 사용하며 이동·삭제·재사용하지 않는다.
- 단계별 Tag와 API Contract 버전, 문서 개정, 제품 Release 버전은 독립적이다. `basic`/`baseline`/`extension`은 출시 선언이 아니다.
- 사람만 완료 Tag를 생성·Push한다. Agent는 증거와 후보 SHA 및 명령을 제시하며 직접 Tag를 생성·Push하거나 Merge하지 않는다.
- 다음 단계는 직전 단계의 Tag 및 인수 확인과 사용자의 명시적 착수 지시 이후 진행한다. Extension에는 G3 완료와 G4 승인도 필요하다.
- 구체적인 검증 기준/태그 명령: [Phase and Tag Guide](agent/guides/phase-tags.md).

## Repository 경계
Basic 구현 구조.
```text
reference-software/
├── core/       # Domain-independent Python library (chatbot_core)
├── backend/    # FastAPI app/, server-only config/, contracts/v0.1.1 snapshot
├── frontend/   # pages, routing, state, API client
├── ui/         # reusable UI components
├── tests/      # core, backend (integration), contract, system, e2e
├── docker/     # Docker/NGINX
├── scripts/    # harness and future development tooling
├── agent/      # shared guides, prompts, handoffs
├── .agents/    # Codex skills
├── .claude/    # Claude Code skills
└── .github/    # contribution templates
```
Backend → Core, Frontend → UI; Frontend ↔ Backend는 계약된 HTTP 인터페이스로만 연결. FastAPI·SQLite·NGINX·Docker는 문서 기준이며 React + Vite는 우선 제안(팀 확정 대상). 실제 물리 분리·클라우드·패키지 배포는 별도 승인 대상.

## 로컬 실행 및 데모
요구 사항: Python 3.12, Node.js ≥ 20.18(권장 22), 선택적으로 Docker(Compose v2). 기본 설정은 네트워크 호출이 없는 결정적 Fake AI(`AI_PROVIDER=fake`)를 사용한다.

```bash
# 1) Python: core + backend
python3 -m venv .venv
.venv/bin/pip install -r backend/requirements.lock
.venv/bin/pip install --no-deps -e core -e backend
.venv/bin/pip install pytest jsonschema referencing ruff   # 개발 도구
# 2) Web: ui + frontend
npm ci
# 3) 개발 서버 (터미널 2개)
cp .env.example .env            # 값 확인; .env는 커밋 금지
(cd backend && set -a && . ../.env && set +a && mkdir -p data && \
  DATABASE_URL=sqlite:///./data/lumen.db ../.venv/bin/uvicorn app.main:create_app_from_env --factory --port 8000)
npm run dev -w frontend          # http://localhost:5173 (/api → 127.0.0.1:8000)
```

Docker + NGINX(same origin, 로컬 HTTP 데모):
```bash
cp .env.example .env
docker compose -f docker/compose.yaml up --build
# http://localhost:8080 — Backend 포트는 외부에 공개하지 않으며 SQLite는 lumen-data 볼륨에 영속
```

검증 명령:
```bash
.venv/bin/ruff check .
.venv/bin/python -m pytest -q                      # unit / integration / contract / system
npm run lint && npm run typecheck && npm test && npm run build
npm run test:e2e                                    # Playwright(로컬 Chrome; CI는 PW_CHANNEL=chromium)
```

| 환경 변수 | 의미 |
|---|---|
| `APP_ENV` | `local`/`test`/`production`. production은 fake AI·비보안 쿠키·http Origin을 거부 |
| `APP_ORIGIN` | POST Origin 허용 목록(쉼표 구분). Origin 누락·불일치는 403 `FORBIDDEN` |
| `DATABASE_URL` | `sqlite:///<파일 경로>` (메모리 DB 금지) |
| `CHATBOT_PROFILE` | 시작 시 선택할 승인 Profile. Basic 허용 목록: `general` |
| `AI_PROVIDER` | `fake` 또는 `anthropic`(실제 과금 호출, 별도 승인 필요) |
| `AI_API_KEY`, `AI_MODEL` | anthropic 사용 시 필수. 기본 모델 제안 `claude-opus-5-5` |
| `AI_TIMEOUT_SECONDS`, `AI_MAX_OUTPUT_TOKENS`, `AI_EFFORT`, `AI_REFUSAL_FALLBACK` | 서버 측 AI 호출 정책(기본 60s, 16000, medium, true) |
| `COOKIE_SECURE` | 운영 HTTPS에서 true 필수, 로컬 HTTP만 false |
| `LOG_LEVEL` | 구조화 JSON 이벤트 로그 수준 |

설정 또는 Profile 오류는 시작 실패로 처리한다(조용한 fallback 없음). 공개 Profile 정보는 `python -m app.tools.export_public_profile --profile general --out frontend/src/generated/public-profile.json`으로 투영하고 CI에서 `--check`로 일치를 검증한다. 프롬프트·서버 설정은 공개 자원에 포함하지 않는다.

## CLI 시작
```bash
git clone https://github.com/lumen-mentis/reference-software.git
cd reference-software
bash scripts/sync-documentation.sh
gh auth status
# Choose one:
codex
claude
```
[Quick Start](agent/guides/quick-start.md) 참고. 최초 Basic 개발은 [공통 개발 프롬프트](agent/prompt/01-basic-development.md)를 Codex 또는 Claude Code에 전달하여 착수하며, 이후 해당 단계 Issue를 기준으로 작업한다.

## 협업 및 품질
- [AGENTS.md](AGENTS.md) / [CLAUDE.md](CLAUDE.md) 공통 지침.
- [Workflow](agent/guides/workflow.md), [Architecture](agent/guides/architecture.md), [GitHub](agent/guides/github.md), [Quality](agent/guides/quality.md), [Handoff](agent/guides/handoff.md).
- Issue 기반 브랜치, PR 및 독립 인간 리뷰. Agent는 승인 범위에서 Issue/PR/Comment 처리 가능. Merge·main 직접 Push·auto-merge·Tag 생성/Push·운영 배포 금지. 두 Repository의 `main` 보호 상태는 2026-12-24 기준 확인됨. 개별 보호 설정의 실제 집행 범위는 사람 관리자가 지속적으로 검증한다.
- Reference Software의 Agent 활동을 팀원 개별 기여 실적으로 허위 산정하지 않음.

## References
- [Lumen Mentis documentation, pinned revision](https://github.com/lumen-mentis/documentation/tree/5cb7f6e8e8a4d41d1441230c941dbb005ae75af7).
- [원본 API Contract upstream](https://github.com/bs7703/B7-1/tree/main/chatbot-api-contracts-main/chatbot-api-contracts) (원본은 고정 문서 스냅샷으로 확인).
