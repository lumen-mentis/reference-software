# 로그인 — POST /api/auth/login

- 협업: A ↔ C; B: 사용자·세션
- 인증: 불필요
- 성공 상태: 200
- [공통 규칙](../../common/rules.md) · [공통 오류](../../common/errors.md) · [OpenAPI Path Item](login.openapi.json)

## 요청 및 응답 예시

Request
```json
{"username":"hong","password":"ExamplePassword123!"}
```
Response (200)
```json
{"success":true,"data":{"user_id":1,"username":"hong"},"error":null}
```
회원가입과 같은 입력 규격. 성공 시 `Set-Cookie` 헤더로 세션을 발급한다. 아이디 또는 비밀번호 불일치 시 401 `INVALID_CREDENTIALS`.

## 스키마 연결

- 요청 본문: [LoginRequest](../../schemas/auth/login-request.schema.json)
- 성공 응답: [UserSuccess](../../schemas/auth/user-success.schema.json)
- 실패 응답: [ErrorResponse](../../schemas/common/error-response.schema.json)

## HTTP 상태 코드

| HTTP | 의미 / 코드 |
|---|---|
| 200 | 성공 |
| 400 | BAD_REQUEST |
| 401 | INVALID_CREDENTIALS |
| 403 | FORBIDDEN |
| 422 | VALIDATION_ERROR |
| 500 | DB_ERROR / INTERNAL_ERROR |

## 서버 처리 규칙

- 사용자 조회 → 비밀번호 검증 → 랜덤 세션 토큰 생성 → 해시와 만료 시각 저장 → 쿠키 발급.
- 응답 JSON에 토큰·비밀번호·해시를 포함하지 않는다.
