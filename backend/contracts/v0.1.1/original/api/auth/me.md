# 현재 사용자 확인 — GET /api/auth/me

- 협업: A ↔ C; B: 세션·사용자
- 인증: 필요 (session_id 쿠키)
- 성공 상태: 200
- [공통 규칙](../../common/rules.md) · [공통 오류](../../common/errors.md) · [OpenAPI Path Item](me.openapi.json)

## 요청 및 응답 예시

Request: 본문 없음.

Response (200)
```json
{"success":true,"data":{"user_id":1,"username":"hong"},"error":null}
```
새로고침 시 로그인 상태 확인에 사용한다. 미인증 또는 만료 세션은 401.

## 스키마 연결

- 요청 본문: 없음
- 성공 응답: [UserSuccess](../../schemas/auth/user-success.schema.json)
- 실패 응답: [ErrorResponse](../../schemas/common/error-response.schema.json)

## HTTP 상태 코드

| HTTP | 의미 / 코드 |
|---|---|
| 200 | 성공 |
| 401 | UNAUTHORIZED |
| 500 | DB_ERROR / INTERNAL_ERROR |

## 서버 처리 규칙

- 세션 쿠키 확인 → 토큰 해시 조회 → 만료 검증 → 사용자 정보 조회.
