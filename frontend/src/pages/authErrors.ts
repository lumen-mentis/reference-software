import { isApiError, type ApiError } from "../api/client";

export interface DisplayError {
  message: string;
  requestId: string | null;
}

export function toDisplayError(error: unknown): DisplayError {
  if (isApiError(error)) return { message: error.message, requestId: error.requestId };
  return { message: "알 수 없는 오류가 발생했습니다.", requestId: null };
}

export function isUnauthorized(error: unknown): error is ApiError {
  return isApiError(error) && error.status === 401;
}
