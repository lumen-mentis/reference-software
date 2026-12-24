# 운영 로그 계약 (C ↔ D, B 협력)

HTTP API가 아닌 내부 함수 계약이다. D가 공통 로거와 미들웨어를 구현하고 C는 서비스 단계별 저장 결과를 기록한다. B는 DB 오류를 숨기지 않고 전달한다.

```python
def log_event(event: str, *, level: str = "INFO", request_id: str | None = None, user_id: int | None = None, **details) -> None:
    ...
```

| 이벤트 | 담당 | 주요 필드 |
|---|---|---|
| request_received | D | request_id, path, method |
| ai_call_start | D | request_id, user_id |
| ai_call_success | D | request_id, latency_ms |
| ai_call_failed / ai_timeout | D | request_id, error_code |
| db_save_success | C | request_id, user_id, chat_id |
| db_save_failed | C | request_id, user_id, error_code |
| request_completed | D | request_id, status, latency_ms |

- 같은 요청에서 동일 UUID를 사용하며 성공 대화 레코드에도 저장한다.
- 인증 전 request_received에는 user_id가 없을 수 있다. 실행되지 않은 단계의 로그를 성공 또는 실패로 기록하지 않는다.
- 비밀번호, API 키, 원본 세션 토큰, 질문·답변 전문, 내부 오류 응답 전문은 운영 로그에 남기지 않는다.
- 실제 로그 직렬화 형식은 팀에서 선택한다. 별도 공개 로그 API는 추가하지 않는다.
