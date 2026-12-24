# 내부 AI 문맥 계약 (C ↔ D)

```json
[
  {"role":"user","content":"FastAPI가 뭐야?"},
  {"role":"assistant","content":"Python 웹 API 프레임워크야."},
  {"role":"user","content":"내가 방금 뭘 물어봤지?"}
]
```

- 백엔드: `build_context(history, question)` → 위 메시지 배열.
- 총괄: `generate_ai_response(messages, request_id, user_id) -> str` → 답변 문자열. 실패 시 공통 AI 예외 발생.
- DB: `save_chat(user_id, question, answer, request_id)` → 저장된 대화 레코드. 저장 커밋 이후 성공을 반환한다.

## 스키마

- [AIMessage](../schemas/internal/ai/ai-message.schema.json)
- [AIContext](../schemas/internal/ai/ai-context.schema.json)

최근 성공 대화 최대 5쌍을 시간순으로 user → assistant 순서로 구성하고 마지막은 현재 user 질문이다. JSON Schema는 배열 크기와 각 항목만 검증하며 교대 순서 및 마지막 역할은 서비스 코드에서 검사한다. 외부 AI API의 전용 형식은 D 담당 모듈에서 변환한다.
