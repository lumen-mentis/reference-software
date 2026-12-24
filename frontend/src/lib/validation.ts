// Client-side checks mirroring contract v0.1.1. The server remains the authority.

export const USERNAME_PATTERN = /^[A-Za-z0-9_]{3,30}$/;
export const PASSWORD_MIN = 8;
export const PASSWORD_MAX = 128;
export const QUESTION_MAX = 2000;

/** Length in Unicode code points (matches server-side character counting). */
export function charLength(value: string): number {
  return Array.from(value).length;
}

export function validateUsername(username: string): string | null {
  if (username.length === 0) return "아이디를 입력해 주세요.";
  if (!USERNAME_PATTERN.test(username)) return "아이디는 영문, 숫자, 밑줄(_) 3~30자로 입력해 주세요.";
  return null;
}

/** Passwords are never trimmed. */
export function validatePassword(password: string): string | null {
  if (password.length === 0) return "비밀번호를 입력해 주세요.";
  const length = charLength(password);
  if (length < PASSWORD_MIN || length > PASSWORD_MAX) {
    return `비밀번호는 ${PASSWORD_MIN}~${PASSWORD_MAX}자로 입력해 주세요.`;
  }
  return null;
}

export function validateQuestion(question: string): string | null {
  const trimmed = question.trim();
  if (trimmed.length === 0) return "질문을 입력해 주세요.";
  if (charLength(trimmed) > QUESTION_MAX) return `질문은 ${QUESTION_MAX}자 이하로 입력해 주세요.`;
  return null;
}
