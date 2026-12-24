# 공통 오류 계약

예: HTTP 504
```json
{"success":false,"data":null,"error":{"code":"AI_TIMEOUT","message":"AI 응답 시간이 초과되었습니다."}}
```

| HTTP | code | 발생 조건 |
|---|---|---|
| 400 | BAD_REQUEST | 기타 잘못된 요청 |
| 401 | INVALID_CREDENTIALS | 로그인 정보 불일치 |
| 401 | UNAUTHORIZED | 미인증 또는 만료 세션 |
| 403 | FORBIDDEN | 허용되지 않은 요청 출처 또는 권한 |
| 409 | USERNAME_EXISTS | 중복 아이디 |
| 422 | VALIDATION_ERROR | 필수 필드 누락, 형식·길이 검증 실패 |
| 500 | DB_ERROR | DB 저장·조회 실패 |
| 500 | INTERNAL_ERROR | 예상하지 못한 서버 오류 |
| 502 | AI_API_ERROR | 외부 AI 호출·응답 형식 오류 |
| 503 | AI_RATE_LIMIT | 외부 AI 사용량 제한 |
| 504 | AI_TIMEOUT | AI 응답 시간 초과 |

FastAPI의 기본 검증 오류도 공통 오류 JSON으로 변환한다. `message`는 사용자 안내용, `code`는 프론트 분기용이다. 외부 API 원본 오류나 내부 스택은 응답에 노출하지 않는다.

## 스키마

- [Error](../schemas/common/error.schema.json)
- [ErrorResponse](../schemas/common/error-response.schema.json)

개별 API에서 허용하는 오류 코드는 해당 API의 OpenAPI Path Item에 정의한다.
