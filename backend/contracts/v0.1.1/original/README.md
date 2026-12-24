# AI 챗봇 공통 API 계약 — 기능별 분리본 v0.1.1

FastAPI + SQLite 4인 팀 개발용. 기존 v0.1의 7개 HTTP API, 쿠키 인증, 공통 응답 형식, 최근 5개 대화 문맥 및 오류 코드를 유지했다. API별 문서와 OpenAPI Path Item, 재사용 가능한 JSON Schema를 분리했다. 추가한 ChatHistoryQuery는 기존 쿼리 파라미터를 별도 검증할 수 있게 표현한 것이며 새로운 API가 아니다.

## 1. API 문서 (사람이 읽는 계약)

| 영역 | API | 문서 | Path Item |
|---|---|---|---|
| auth | `POST /api/auth/register` | [회원가입](api/auth/register.md) | [JSON](api/auth/register.openapi.json) |
| auth | `POST /api/auth/login` | [로그인](api/auth/login.md) | [JSON](api/auth/login.openapi.json) |
| auth | `POST /api/auth/logout` | [로그아웃](api/auth/logout.md) | [JSON](api/auth/logout.openapi.json) |
| auth | `GET /api/auth/me` | [현재 사용자 확인](api/auth/me.md) | [JSON](api/auth/me.openapi.json) |
| chat | `POST /api/chat` | [AI 질문 및 응답](api/chat/send-question.md) | [JSON](api/chat/send-question.openapi.json) |
| history | `GET /api/me/chats` | [내 대화 기록 조회](api/history/list-chats.md) | [JSON](api/history/list-chats.openapi.json) |
| ops | `GET /api/health` | [서버 상태 확인](api/ops/health.md) | [JSON](api/ops/health.openapi.json) |

## 2. JSON Schema (기계 검증용)

| 영역 | 스키마 |
|---|---|
| auth | [RegisterRequest](schemas/auth/register-request.schema.json), [LoginRequest](schemas/auth/login-request.schema.json), [User](schemas/auth/user.schema.json), [RegisteredUser](schemas/auth/registered-user.schema.json), [RegisterSuccess](schemas/auth/register-success.schema.json), [UserSuccess](schemas/auth/user-success.schema.json), [LogoutSuccess](schemas/auth/logout-success.schema.json) |
| chat | [ChatRequest](schemas/chat/chat-request.schema.json), [Chat](schemas/chat/chat.schema.json), [ChatSuccess](schemas/chat/chat-success.schema.json) |
| history | [ChatHistory](schemas/history/chat-history.schema.json), [ChatHistorySuccess](schemas/history/chat-history-success.schema.json), [ChatHistoryQuery](schemas/history/chat-history-query.schema.json) |
| ops | [Health](schemas/ops/health.schema.json), [HealthSuccess](schemas/ops/health-success.schema.json) |
| common | [Error](schemas/common/error.schema.json), [ErrorResponse](schemas/common/error-response.schema.json) |
| internal/ai | [AIMessage](schemas/internal/ai/ai-message.schema.json), [AIContext](schemas/internal/ai/ai-context.schema.json) |

## 3. 공통 및 내부 계약

- [공통 HTTP 규칙](common/rules.md), [공통 오류](common/errors.md)
- [AI 문맥](internal/ai-context.md), [로깅](internal/logging.md), [DB Repository](internal/repository.md)
- [OpenAPI 인덱스](openapi.json): 개별 API와 스키마를 상대 경로 `$ref`로 연결한다. 인덱스에는 전체 내용이 중복 저장되지 않는다.

## 4. 담당자별 작업 범위

| 담당 | 주요 참고 파일 | 책임 |
|---|---|---|
| A 프론트 | api/auth, api/chat, api/history, schemas/common | JSON 규격에 맞춘 요청·응답 및 오류 UI |
| B 데이터베이스 | internal/repository.md, schemas/auth, schemas/chat, schemas/history | 내부 레코드, 저장·조회, 사용자 필터 |
| C 백엔드 | api/*, schemas/auth, schemas/chat, schemas/history, common/* | Router, Pydantic, 인증, 서비스 |
| D 총괄+로그 | api/ops, schemas/ops, schemas/internal/ai, internal/logging.md, common/* | AI 모듈, 공통 오류, 요청 추적, 통합·배포 |

## 5. 저장소 적용

이 폴더 전체를 프로젝트 `docs/api-contracts/`에 배치한다. 상대 경로 연결을 유지하기 위해 파일을 임의로 옮기거나 개별 JSON만 복사하지 않는다. 요청 본문이 없는 GET 및 로그아웃은 별도의 빈 JSON 스키마를 만들지 않았다. 로그인과 현재 사용자 조회는 같은 성공 응답을 공유한다.

`openapi.json`은 여러 파일로 구성된 OpenAPI 3.1 명세의 진입점이다. 외부 `$ref`를 지원하는 도구에서 전체 폴더를 함께 제공해야 한다. 단일 JSON 업로드만 지원하는 도구에는 별도 번들 작업이 필요할 수 있다. `.schema.json`은 JSON Schema Draft 2020-12 형식이다.

규격 변경은 관련 팀원이 합의한 후 PR로 API 문서, Path Item, 스키마 및 관련 구현을 함께 갱신한다.

## 6. 검증 및 범위

- 19개 JSON Schema의 Draft 2020-12 메타스키마 검사 완료.
- 기존 API 요청·응답 예시 44개 검증 및 전체 JSON 상대 경로 참조 확인 완료.
- 주요 입력 및 문맥 검증 사례 8개 확인 완료.
- OpenAPI 전용 검증기, 실제 FastAPI 서버, DB, 배포 동작은 검증하지 않았다. 이 패키지는 구현 전 팀 공통 계약서이다.
