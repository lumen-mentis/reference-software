# 내 대화 기록 조회 — GET /api/me/chats

- 협업: A ↔ C; B: 사용자별 조회
- 인증: 필요 (session_id 쿠키)
- 성공 상태: 200
- [공통 규칙](../../common/rules.md) · [공통 오류](../../common/errors.md) · [OpenAPI Path Item](list-chats.openapi.json)

## 요청 및 응답 예시

Request: 본문 없음. `limit` 기본 20, 범위 1~100; `before_id` 선택, 양의 정수.

Response (200)
```json
{"success":true,"data":{"items":[{"chat_id":101,"question":"FastAPI가 무엇인가요?","answer":"Python 기반 웹 API 프레임워크입니다.","created_at":"2026-12-13T06:30:00Z"}],"next_cursor":null},"error":null}
```
항상 인증된 사용자 기록만 ID 내림차순으로 반환한다. 기록이 없으면 `items: []`. 추가 기록이 존재할 때 `next_cursor`는 마지막 반환 ID이며, 없으면 null. 다음 요청은 `/api/me/chats?limit=20&before_id=101`처럼 조회한다.

## 스키마 연결

- 요청 본문: 없음
- 쿼리 파라미터: [ChatHistoryQuery](../../schemas/history/chat-history-query.schema.json)
- 성공 응답: [ChatHistorySuccess](../../schemas/history/chat-history-success.schema.json)
- 실패 응답: [ErrorResponse](../../schemas/common/error-response.schema.json)

## HTTP 상태 코드

| HTTP | 의미 / 코드 |
|---|---|
| 200 | 성공 |
| 401 | UNAUTHORIZED |
| 422 | VALIDATION_ERROR |
| 500 | DB_ERROR / INTERNAL_ERROR |

## 서버 처리 규칙

- 인증 → 사용자 ID로 필터링 → ID 내림차순 조회 → limit 및 커서 처리.
- 추가 데이터 존재 여부는 limit+1 조회 등으로 판단하고 최대 limit개만 반환한다.
