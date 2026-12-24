# Lumen — Reference Software

*Illuminate the Mind, Enlighten the World.*

## Abstract
Lumen의 실행 가능한 참조 구현을 개발하는 저장소. [lumen-mentis/documentation](https://github.com/lumen-mentis/documentation)은 기획·설계·계약·품질의 정본이다. Reference Software는 Basic → Baseline → 승인된 Extension 순으로 해당 요구사항을 구현 및 검증하며, 향후 독립 Core/Backend/Frontend/UI 저장소로 옮길 수 있는 논리적 경계를 유지한다. 기존 문서 버전 v1.6과 Contract v0.1.1을 출발 기준으로 고정한다. 현재 상태는 하네스 초기화이며, 애플리케이션 구현·테스트·배포는 시작하지 않았다.

## 목차
- 설계 정본
- 개발 방향
- Repository 경계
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
| 단계 | 범위 | Gate |
|---|---|---|
| Basic | 주제 독립 인증·REST API·DB·AI·대화 이력·예외·로깅, general Profile | 공통 기능과 계약 검증 |
| Baseline v0.1.1 | 동일 코드에 codyssey Profile, Manager/Tutor 정책, 7 HTTP API·3 tables·최근 성공 Q/A 최대 5쌍 | G3 필수 검증 |
| Extension v0.2 제안 | 다중 대화방·Project·Tag·관리자 문맥 설정, 제안 27 operations·8 tables | G3 완료 및 G4 승인 전 구현 금지 |

## Repository 경계
예정 구조(아래 구현 디렉터리는 후속 개발에서 생성).
```text
reference-software/
├── core/       # Domain-independent Python library
├── backend/    # FastAPI, auth, services, repositories, config
├── frontend/   # pages, routing, state, API client
├── ui/         # reusable UI components
├── tests/      # unit, integration, contract, e2e
├── docker/     # Docker/NGINX
├── scripts/    # harness and future development tooling
├── agent/      # shared guides, handoffs
├── .agents/    # Codex skills
├── .claude/    # Claude Code skills
└── .github/    # contribution templates
```
Backend → Core, Frontend → UI; Frontend ↔ Backend는 계약된 HTTP 인터페이스로만 연결. FastAPI·SQLite·NGINX·Docker는 문서 기준이며 React + Vite는 우선 제안(팀 확정 대상). 실제 물리 분리·클라우드·패키지 배포는 별도 승인 대상.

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
[Quick Start](agent/guides/quick-start.md) 참고. 실제 구현은 지시된 Issue부터 착수.

## 협업 및 품질
- [AGENTS.md](AGENTS.md) / [CLAUDE.md](CLAUDE.md) 공통 지침.
- [Workflow](agent/guides/workflow.md), [Architecture](agent/guides/architecture.md), [GitHub](agent/guides/github.md), [Quality](agent/guides/quality.md), [Handoff](agent/guides/handoff.md).
- Issue 기반 브랜치, PR 및 독립 인간 리뷰. Agent는 승인 범위에서 Issue/PR/Comment 처리 가능. Merge·main 직접 Push·auto-merge·운영 배포 금지.
- Reference Software의 Agent 활동을 팀원 개별 기여 실적으로 허위 산정하지 않음.

## References
- [Lumen Mentis documentation, pinned revision](https://github.com/lumen-mentis/documentation/tree/5cb7f6e8e8a4d41d1441230c941dbb005ae75af7).
- [원본 API Contract upstream](https://github.com/bs7703/B7-1/tree/main/chatbot-api-contracts-main/chatbot-api-contracts) (원본은 고정 문서 스냅샷으로 확인).
