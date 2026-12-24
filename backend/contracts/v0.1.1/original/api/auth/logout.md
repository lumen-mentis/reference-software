# 로그아웃 — POST /api/auth/logout

- 협업: A ↔ C; B: 세션 삭제
- 인증: 필요 (session_id 쿠키)
- 성공 상태: 200
- [공통 규칙](../../common/rules.md) · [공통 오류](../../common/errors.md) · [OpenAPI Path Item](logout.openapi.json)

## 요청 및 응답 예시

Request: 본문 없음.

Response (200)
```json
{"success":true,"data":null,"error":null}
```
서버 세션을 삭제하고 쿠키를 만료시킨다. 미인증 요청은 401.

## 스키마 연결

- 요청 본문: 없음
- 성공 응답: [LogoutSuccess](../../schemas/auth/logout-success.schema.json)
- 실패 응답: [ErrorResponse](../../schemas/common/error-response.schema.json)

## HTTP 상태 코드

| HTTP | 의미 / 코드 |
|---|---|
| 200 | 성공 |
| 401 | UNAUTHORIZED |
| 403 | FORBIDDEN |
| 500 | DB_ERROR / INTERNAL_ERROR |

## 서버 처리 규칙

- 인증 세션 확인 → DB 세션 삭제 → 동일 Path의 쿠키 만료 → 성공 반환.
