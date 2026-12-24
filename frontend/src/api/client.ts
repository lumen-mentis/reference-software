import type { Chat, ChatPage, Credentials, Envelope, RegisterData, User } from "./types";

/** Client-side only codes; never sent to the server. */
export const NETWORK_ERROR = "NETWORK_ERROR";
export const INVALID_RESPONSE = "INVALID_RESPONSE";

const GENERIC_NETWORK_MESSAGE = "서버에 연결할 수 없습니다. 네트워크 상태를 확인한 뒤 다시 시도해 주세요.";
const GENERIC_INVALID_MESSAGE = "서버 응답을 처리할 수 없습니다. 잠시 후 다시 시도해 주세요.";

export class ApiError extends Error {
  readonly status: number;
  readonly code: string;
  readonly requestId: string | null;

  constructor(status: number, code: string, message: string, requestId: string | null) {
    super(message);
    this.name = "ApiError";
    this.status = status;
    this.code = code;
    this.requestId = requestId;
  }
}

export function isApiError(value: unknown): value is ApiError {
  return value instanceof ApiError;
}

export interface ApiResult<T> {
  data: T;
  status: number;
  requestId: string | null;
}

const API_BASE = "/api";

function isEnvelope(value: unknown): value is Envelope<unknown> {
  if (typeof value !== "object" || value === null) return false;
  const record = value as Record<string, unknown>;
  if (record.success === true) return "data" in record;
  if (record.success === false) {
    const error = record.error as Record<string, unknown> | null | undefined;
    return typeof error === "object" && error !== null && typeof error.code === "string" && typeof error.message === "string";
  }
  return false;
}

interface RequestOptions {
  method: "GET" | "POST";
  /** JSON body. Omit entirely to send no body (e.g. logout). */
  body?: unknown;
  query?: Record<string, string | number | undefined>;
}

export async function request<T>(path: string, options: RequestOptions): Promise<ApiResult<T>> {
  const params = new URLSearchParams();
  for (const [key, value] of Object.entries(options.query ?? {})) {
    if (value !== undefined) params.set(key, String(value));
  }
  const query = params.toString();
  const url = `${API_BASE}${path}${query ? `?${query}` : ""}`;

  const headers: Record<string, string> = { Accept: "application/json" };
  const init: RequestInit = { method: options.method, credentials: "same-origin", headers };
  if (options.body !== undefined) {
    headers["Content-Type"] = "application/json";
    init.body = JSON.stringify(options.body);
  }

  let response: Response;
  try {
    response = await fetch(url, init);
  } catch {
    throw new ApiError(0, NETWORK_ERROR, GENERIC_NETWORK_MESSAGE, null);
  }

  const requestId = response.headers.get("X-Request-ID");
  let payload: unknown;
  try {
    payload = await response.json();
  } catch {
    throw new ApiError(response.status, INVALID_RESPONSE, GENERIC_INVALID_MESSAGE, requestId);
  }

  if (!isEnvelope(payload)) {
    throw new ApiError(response.status, INVALID_RESPONSE, GENERIC_INVALID_MESSAGE, requestId);
  }
  if (!payload.success) {
    throw new ApiError(response.status, payload.error.code, payload.error.message, requestId);
  }
  if (!response.ok) {
    // A success envelope with an error status violates the contract.
    throw new ApiError(response.status, INVALID_RESPONSE, GENERIC_INVALID_MESSAGE, requestId);
  }
  return { data: payload.data as T, status: response.status, requestId };
}

export const api = {
  register(credentials: Credentials) {
    return request<RegisterData>("/auth/register", {
      method: "POST",
      body: { username: credentials.username, password: credentials.password },
    });
  },
  login(credentials: Credentials) {
    return request<User>("/auth/login", {
      method: "POST",
      body: { username: credentials.username, password: credentials.password },
    });
  },
  logout() {
    return request<null>("/auth/logout", { method: "POST" });
  },
  me() {
    return request<User>("/auth/me", { method: "GET" });
  },
  sendChat(question: string) {
    return request<Chat>("/chat", { method: "POST", body: { question } });
  },
  listChats(params: { limit?: number; beforeId?: number | null } = {}) {
    return request<ChatPage>("/me/chats", {
      method: "GET",
      query: { limit: params.limit, before_id: params.beforeId ?? undefined },
    });
  },
  health() {
    return request<{ status: string }>("/health", { method: "GET" });
  },
};

export type Api = typeof api;
