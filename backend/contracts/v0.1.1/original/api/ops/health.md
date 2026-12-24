# 서버 상태 확인 — GET /api/health

- 협업: D: 운영; C: 라우터
- 인증: 불필요
- 성공 상태: 200
- [공통 규칙](../../common/rules.md) · [공통 오류](../../common/errors.md) · [OpenAPI Path Item](health.openapi.json)

## 요청 및 응답 예시

Request: 본문 없음.

Response (200)
```json
{"success":true,"data":{"status":"ok"},"error":null}
```
서버의 응답 가능 여부만 확인한다. AI API나 DB 정상 여부까지 보장하는 것은 아니다.

## 스키마 연결

- 요청 본문: 없음
- 성공 응답: [HealthSuccess](../../schemas/ops/health-success.schema.json)
- 실패 응답: [ErrorResponse](../../schemas/common/error-response.schema.json)

## HTTP 상태 코드

| HTTP | 의미 / 코드 |
|---|---|
| 200 | 성공 |
| 500 | DB_ERROR / INTERNAL_ERROR |

## 서버 처리 규칙

- 서버 응답 가능 여부를 반환한다. AI 또는 DB의 정상 여부를 보장하는 readiness API는 아니다.
