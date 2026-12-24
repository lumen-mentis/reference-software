import { describe, expect, it, vi } from "vitest";
import { api, ApiError, INVALID_RESPONSE, NETWORK_ERROR } from "../api/client";
import { fail, mockFetch, ok } from "./fetchMock";

const RID = "11111111-2222-4333-8444-555555555555";

describe("api client", () => {
  it("parses a success envelope and captures X-Request-ID", async () => {
    const { calls } = mockFetch({ "GET /api/auth/me": { ...ok({ user_id: 1, username: "alice" }), requestId: RID } });
    const result = await api.me();
    expect(result).toEqual({ data: { user_id: 1, username: "alice" }, status: 200, requestId: RID });
    expect(calls[0]?.init?.credentials).toBe("same-origin");
    expect(calls[0]?.url).toBe("/api/auth/me");
  });

  it("throws a typed ApiError from a failure envelope", async () => {
    mockFetch({ "POST /api/auth/login": fail(401, "INVALID_CREDENTIALS", "아이디 또는 비밀번호가 올바르지 않습니다.", RID) });
    const error = await api.login({ username: "alice", password: "password1" }).catch((e: unknown) => e);
    expect(error).toBeInstanceOf(ApiError);
    expect(error).toMatchObject({ status: 401, code: "INVALID_CREDENTIALS", message: "아이디 또는 비밀번호가 올바르지 않습니다.", requestId: RID });
  });

  it("maps a non-JSON response to a generic error and keeps the request id", async () => {
    mockFetch({ "POST /api/chat": { status: 502, raw: "<html>Bad Gateway</html>", requestId: RID } });
    const error = (await api.sendChat("hi").catch((e: unknown) => e)) as ApiError;
    expect(error.code).toBe(INVALID_RESPONSE);
    expect(error.status).toBe(502);
    expect(error.requestId).toBe(RID);
    expect(error.message).not.toContain("html");
  });

  it("maps an envelope-less JSON body to a generic error", async () => {
    mockFetch({ "GET /api/auth/me": { status: 500, body: { detail: "boom" } } });
    const error = (await api.me().catch((e: unknown) => e)) as ApiError;
    expect(error.code).toBe(INVALID_RESPONSE);
    expect(error.message).not.toContain("boom");
  });

  it("maps a network failure to NETWORK_ERROR without a request id", async () => {
    vi.stubGlobal("fetch", vi.fn().mockRejectedValue(new TypeError("Failed to fetch")));
    const error = (await api.me().catch((e: unknown) => e)) as ApiError;
    expect(error).toMatchObject({ status: 0, code: NETWORK_ERROR, requestId: null });
  });

  it("sends logout with no body and no content-type", async () => {
    const { calls } = mockFetch({ "POST /api/auth/logout": ok(null) });
    await api.logout();
    expect(calls).toHaveLength(1);
    expect(calls[0]?.method).toBe("POST");
    expect(calls[0]?.body).toBeUndefined();
    const headers = calls[0]?.init?.headers as Record<string, string>;
    expect(headers["Content-Type"]).toBeUndefined();
  });

  it("sends only username and password on register/login and never a user_id", async () => {
    const { calls } = mockFetch({
      "POST /api/auth/register": ok({ user_id: 1, username: "alice", created_at: "2026-12-13T06:00:00Z" }, 201),
      "POST /api/auth/login": ok({ user_id: 1, username: "alice" }),
    });
    await api.register({ username: "alice", password: " spaced pw " });
    await api.login({ username: "alice", password: " spaced pw " });
    for (const call of calls) {
      expect(JSON.parse(String(call.body))).toEqual({ username: "alice", password: " spaced pw " });
      const headers = call.init?.headers as Record<string, string>;
      expect(headers["Content-Type"]).toBe("application/json");
    }
  });

  it("builds the history query with limit and before_id", async () => {
    const { calls } = mockFetch({ "GET /api/me/chats": [ok({ items: [], next_cursor: null }), ok({ items: [], next_cursor: null })] });
    await api.listChats({ limit: 20 });
    await api.listChats({ limit: 20, beforeId: 103 });
    expect(calls[0]?.url).toBe("/api/me/chats?limit=20");
    expect(calls[1]?.url).toBe("/api/me/chats?limit=20&before_id=103");
  });

  it("sends the chat question as the only field", async () => {
    const { calls } = mockFetch({ "POST /api/chat": ok({ chat_id: 1, question: "q", answer: "a", created_at: "2026-12-13T06:30:00Z" }) });
    await api.sendChat("q");
    expect(JSON.parse(String(calls[0]?.body))).toEqual({ question: "q" });
  });
});
