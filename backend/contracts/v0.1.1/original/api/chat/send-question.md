# AI 질문 및 응답 — POST /api/chat

- 협업: A ↔ C; B: 대화 저장·조회; D: AI·로그
- 인증: 필요 (session_id 쿠키)
- 성공 상태: 200
- [공통 규칙](../../common/rules.md) · [공통 오류](../../common/errors.md) · [OpenAPI Path Item](send-question.openapi.json)

## 요청 및 응답 예시

Request
```json
{"question":"FastAPI가 무엇인가요?"}
```
Response (200)
```json
{"success":true,"data":{"chat_id":101,"question":"FastAPI가 무엇인가요?","answer":"Python 기반 웹 API 프레임워크입니다.","created_at":"2026-12-13T06:30:00Z"},"error":null}
```
`question`: 양쪽 공백 제거 후 1~2000자. 공백만 있는 입력은 422. 서버는 인증된 사용자 기준 최근 5개 성공 대화 쌍을 오래된 순서부터 구성하고 현재 질문을 추가해 AI를 호출한다. AI 응답과 질문의 DB 저장까지 성공하면 200을 반환한다. AI 실패·타임아웃 또는 DB 저장 실패 시 오류 응답을 반환하며 성공 대화로 기록하지 않는다.

## 스키마 연결

- 요청 본문: [ChatRequest](../../schemas/chat/chat-request.schema.json)
- 성공 응답: [ChatSuccess](../../schemas/chat/chat-success.schema.json)
- 실패 응답: [ErrorResponse](../../schemas/common/error-response.schema.json)

## HTTP 상태 코드

| HTTP | 의미 / 코드 |
|---|---|
| 200 | 성공 |
| 400 | BAD_REQUEST |
| 401 | UNAUTHORIZED |
| 403 | FORBIDDEN |
| 422 | VALIDATION_ERROR |
| 500 | DB_ERROR / INTERNAL_ERROR |
| 502 | AI_API_ERROR |
| 503 | AI_RATE_LIMIT |
| 504 | AI_TIMEOUT |

## 서버 처리 규칙

- 인증 → 질문 공백 제거 및 검증 → 최근 5개 성공 대화 조회 → AI 문맥 생성 → AI 호출 → 대화 저장 커밋 → 성공 응답.
- AI 실패 시 저장하지 않는다. DB 저장 실패 시 성공 응답을 반환하지 않는다.
- 운영 로그의 request_id를 동일 대화 레코드에도 저장한다.
