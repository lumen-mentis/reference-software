# 공통 HTTP 계약

- 프론트와 API는 동일 출처에서 제공한다. API 기본 경로는 `/api`이다.
- 요청 본문 및 응답은 `application/json`을 사용한다. 본문이 없는 요청은 제외한다.
- 필드 이름은 `snake_case`, 사용자 및 대화 ID는 양의 정수, 생성 시각은 UTC ISO 8601 문자열(`2026-12-13T06:00:00Z`)로 통일한다.
- 인증은 서버 발급 `session_id` 쿠키를 사용한다. 로그인 시 설정하고 로그아웃 시 만료시킨다. 운영 환경은 HTTPS, HttpOnly, Secure, SameSite=Lax, Path=/, Max-Age=86400을 사용한다. 로컬 HTTP에서만 Secure를 해제할 수 있다. 서버는 POST 요청의 Origin이 허용된 출처인지 검사한다.
- 프론트는 `user_id`, API 키, 세션 토큰을 요청 JSON으로 보내지 않는다. 서버가 인증된 사용자 ID를 결정한다.
- 성공 응답은 `success: true`, `data: 결과`, `error: null`; 실패 응답은 `success: false`, `data: null`, `error: {code, message}`로 통일한다. HTTP 상태 코드도 함께 사용한다.
- 응답 헤더 `X-Request-ID`는 서버가 생성한 요청 추적 ID이다. 운영 로그와 저장된 대화를 연결한다. API 키, 비밀번호, 세션 토큰은 로그에 남기지 않는다.

## 변경 규칙

- 공통 규격 변경은 관련 담당자와 합의하고 문서 및 스키마를 같은 PR에서 수정한다.
- 요청 본문 없는 API에 빈 JSON 객체를 요구하지 않는다.
- `X-Request-ID`는 UUID 형식으로 서버에서 생성한다.
- JSON Schema는 데이터 검증 계약이며, 인증·DB 제약·문맥 순서 같은 비즈니스 규칙은 서버 구현에서 검증한다.
