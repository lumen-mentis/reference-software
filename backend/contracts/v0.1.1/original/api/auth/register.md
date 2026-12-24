# 회원가입 — POST /api/auth/register

- 협업: A ↔ C; B: 사용자 저장
- 인증: 불필요
- 성공 상태: 201
- [공통 규칙](../../common/rules.md) · [공통 오류](../../common/errors.md) · [OpenAPI Path Item](register.openapi.json)

## 요청 및 응답 예시

Request
```json
{"username":"hong","password":"ExamplePassword123!"}
```
Response (201)
```json
{"success":true,"data":{"user_id":1,"username":"hong","created_at":"2026-12-13T06:00:00Z"},"error":null}
```
`username`: 영문·숫자·밑줄 3~30자(대소문자 구분). `password`: 8~128자. 중복 이름은 409. 비밀번호는 해싱하여 저장하고 응답에 포함하지 않는다. 회원가입 후 별도로 로그인한다.

## 스키마 연결

- 요청 본문: [RegisterRequest](../../schemas/auth/register-request.schema.json)
- 성공 응답: [RegisterSuccess](../../schemas/auth/register-success.schema.json)
- 실패 응답: [ErrorResponse](../../schemas/common/error-response.schema.json)

## HTTP 상태 코드

| HTTP | 의미 / 코드 |
|---|---|
| 201 | 성공 |
| 400 | BAD_REQUEST |
| 403 | FORBIDDEN |
| 409 | USERNAME_EXISTS |
| 422 | VALIDATION_ERROR |
| 500 | DB_ERROR / INTERNAL_ERROR |

## 서버 처리 규칙

- 입력 형식 검증 → 비밀번호 해싱 → 사용자 저장 → 공개 사용자 정보 반환.
- 중복 확인은 DB UNIQUE 제약을 포함해 처리한다. 동시 가입도 409로 처리한다.
