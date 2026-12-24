import { cleanup, screen, waitFor, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { afterEach, describe, expect, it } from "vitest";
import type { Chat } from "../api/types";
import { publicProfile } from "../lib/profile";
import { currentPath, renderApp } from "./renderApp";
import { fail, mockFetch, ok, type MockResponse } from "./fetchMock";

afterEach(cleanup);

const ME = ok({ user_id: 7, username: "alice" });
const UNAUTH = fail(401, "UNAUTHORIZED", "로그인이 필요합니다.");

function chat(id: number, overrides: Partial<Chat> = {}): Chat {
  return { chat_id: id, question: `question ${id}`, answer: `answer ${id}`, created_at: "2026-12-13T06:30:00Z", ...overrides };
}

function deferred<T>() {
  let resolve!: (value: T) => void;
  const promise = new Promise<T>((r) => (resolve = r));
  return { promise, resolve };
}

describe("auth guard", () => {
  it("redirects to /login with a notice when /api/auth/me returns 401", async () => {
    const { calls } = mockFetch({ "GET /api/auth/me": UNAUTH });
    renderApp("/chat");
    expect(await screen.findByRole("heading", { name: "로그인" })).toBeTruthy();
    expect(currentPath.value).toBe("/login");
    expect(screen.getByRole("status").textContent).toContain("로그인이 필요합니다");
    // Protected history must never be requested while unauthenticated.
    expect(calls.some((c) => c.path === "/api/me/chats")).toBe(false);
  });

  it("does not render protected content while the session check is pending", async () => {
    const pending = deferred<MockResponse>();
    mockFetch({ "GET /api/auth/me": () => pending.promise, "GET /api/me/chats": ok({ items: [], next_cursor: null }) });
    renderApp("/chat");
    expect(screen.getByText("로그인 상태를 확인하는 중…")).toBeTruthy();
    expect(screen.queryByLabelText("질문")).toBeNull();
    pending.resolve(ME);
    expect(await screen.findByLabelText("질문")).toBeTruthy();
  });

  it("/ redirects to /chat when authenticated", async () => {
    mockFetch({ "GET /api/auth/me": ME, "GET /api/me/chats": ok({ items: [], next_cursor: null }) });
    renderApp("/");
    expect(await screen.findByLabelText("질문")).toBeTruthy();
    expect(currentPath.value).toBe("/chat");
  });

  it("shows the service name and description only from the public profile, plus the AI notice", async () => {
    mockFetch({ "GET /api/auth/me": UNAUTH });
    renderApp("/login");
    await screen.findByRole("heading", { name: "로그인" });
    expect(screen.getByText(publicProfile.name)).toBeTruthy();
    expect(screen.getByText(/부정확할 수 있습니다/)).toBeTruthy();
  });
});

describe("login and register", () => {
  it("shows client-side validation and does not call the server", async () => {
    const user = userEvent.setup();
    const { calls } = mockFetch({ "GET /api/auth/me": UNAUTH });
    renderApp("/login");
    await user.type(await screen.findByLabelText("아이디"), "ab");
    await user.type(screen.getByLabelText("비밀번호"), "1234567");
    await user.click(screen.getByRole("button", { name: "로그인" }));
    expect(screen.getByText(/3~30자/)).toBeTruthy();
    expect(screen.getByText(/8~128자/)).toBeTruthy();
    expect(calls.filter((c) => c.path === "/api/auth/login")).toHaveLength(0);
  });

  it("shows the 401 INVALID_CREDENTIALS message with the request id", async () => {
    const user = userEvent.setup();
    mockFetch({
      "GET /api/auth/me": UNAUTH,
      "POST /api/auth/login": fail(401, "INVALID_CREDENTIALS", "아이디 또는 비밀번호가 올바르지 않습니다.", "rid-login"),
    });
    renderApp("/login");
    await user.type(await screen.findByLabelText("아이디"), "alice");
    await user.type(screen.getByLabelText("비밀번호"), "password1");
    await user.click(screen.getByRole("button", { name: "로그인" }));
    expect(await screen.findByText("아이디 또는 비밀번호가 올바르지 않습니다.")).toBeTruthy();
    expect(screen.getByTestId("request-id").textContent).toBe("rid-login");
    expect(currentPath.value).toBe("/login");
  });

  it("logs in and navigates to chat; submit is disabled while pending (no duplicate POST)", async () => {
    const user = userEvent.setup();
    const pending = deferred<MockResponse>();
    const { calls } = mockFetch({
      "GET /api/auth/me": UNAUTH,
      "POST /api/auth/login": () => pending.promise,
      "GET /api/me/chats": ok({ items: [], next_cursor: null }),
    });
    renderApp("/login");
    await user.type(await screen.findByLabelText("아이디"), "alice");
    await user.type(screen.getByLabelText("비밀번호"), "password1");
    await user.click(screen.getByRole("button", { name: "로그인" }));
    const busy = screen.getByRole("button", { name: "로그인 중…" });
    expect(busy).toHaveProperty("disabled", true);
    await user.click(busy);
    pending.resolve(ok({ user_id: 7, username: "alice" }));
    expect(await screen.findByLabelText("질문")).toBeTruthy();
    expect(calls.filter((c) => c.path === "/api/auth/login")).toHaveLength(1);
    expect(screen.getByText("alice")).toBeTruthy();
  });

  it("register success sends the user to login with a success notice (no auto login)", async () => {
    const user = userEvent.setup();
    const { calls } = mockFetch({
      "GET /api/auth/me": UNAUTH,
      "POST /api/auth/register": ok({ user_id: 1, username: "alice", created_at: "2026-12-13T06:00:00Z" }, 201),
    });
    renderApp("/register");
    await user.type(await screen.findByLabelText("아이디"), "alice");
    await user.type(screen.getByLabelText("비밀번호"), "password1");
    await user.click(screen.getByRole("button", { name: "가입하기" }));
    expect(await screen.findByText("가입이 완료되었습니다. 로그인해 주세요.")).toBeTruthy();
    expect(currentPath.value).toBe("/login");
    expect(calls.filter((c) => c.path === "/api/auth/login")).toHaveLength(0);
  });

  it("register shows the 409 USERNAME_EXISTS message", async () => {
    const user = userEvent.setup();
    mockFetch({ "GET /api/auth/me": UNAUTH, "POST /api/auth/register": fail(409, "USERNAME_EXISTS", "이미 사용 중인 아이디입니다.") });
    renderApp("/register");
    await user.type(await screen.findByLabelText("아이디"), "alice");
    await user.type(screen.getByLabelText("비밀번호"), "password1");
    await user.click(screen.getByRole("button", { name: "가입하기" }));
    expect((await screen.findAllByText("이미 사용 중인 아이디입니다.")).length).toBeGreaterThan(0);
    expect(screen.getByLabelText("아이디").getAttribute("aria-invalid")).toBe("true");
  });
});

describe("chat", () => {
  it("renders history oldest→newest in the conversation", async () => {
    mockFetch({ "GET /api/auth/me": ME, "GET /api/me/chats": ok({ items: [chat(3), chat(2), chat(1)], next_cursor: null }) });
    renderApp("/chat");
    const log = await screen.findByRole("log");
    await waitFor(() => expect(within(log).getAllByRole("listitem")).toHaveLength(6));
    const texts = within(log).getAllByRole("listitem").map((li) => li.querySelector(".lu-bubble__text")?.textContent);
    expect(texts).toEqual(["question 1", "answer 1", "question 2", "answer 2", "question 3", "answer 3"]);
  });

  it("renders answers as plain text", async () => {
    mockFetch({
      "GET /api/auth/me": ME,
      "GET /api/me/chats": ok({ items: [chat(1, { answer: "<img src=x onerror=alert(1)><script>alert(1)</script>" })], next_cursor: null }),
    });
    const { container } = renderApp("/chat");
    await screen.findAllByText("<img src=x onerror=alert(1)><script>alert(1)</script>");
    expect(container.querySelector("script")).toBeNull();
    expect(container.querySelector("img")).toBeNull();
  });

  it("sends a question, disables input while sending, and appends only the server's committed record", async () => {
    const user = userEvent.setup();
    const pending = deferred<MockResponse>();
    const { calls } = mockFetch({
      "GET /api/auth/me": ME,
      "GET /api/me/chats": ok({ items: [], next_cursor: null }),
      "POST /api/chat": () => pending.promise,
    });
    renderApp("/chat");
    const textarea = (await screen.findByLabelText("질문")) as HTMLTextAreaElement;
    await user.type(textarea, "  What is HTTP?  ");
    await user.keyboard("{Enter}");
    expect(textarea.disabled).toBe(true);
    expect(screen.getByRole("button", { name: "전송 중…" })).toHaveProperty("disabled", true);
    expect(screen.getByText("답변을 생성하는 중…")).toBeTruthy();
    pending.resolve(ok({ chat_id: 42, question: "What is HTTP?", answer: "Server says hi", created_at: "2026-12-13T06:30:00Z" }));
    expect((await screen.findAllByText("Server says hi")).length).toBeGreaterThan(0);
    expect(textarea.value).toBe("");
    const posts = calls.filter((c) => c.method === "POST" && c.path === "/api/chat");
    expect(posts).toHaveLength(1);
    expect(JSON.parse(String(posts[0]?.body))).toEqual({ question: "What is HTTP?" });
  });

  it("keeps the question and shows the server message and request id on error; never auto-resends", async () => {
    const user = userEvent.setup();
    const { calls } = mockFetch({
      "GET /api/auth/me": ME,
      "GET /api/me/chats": ok({ items: [], next_cursor: null }),
      "POST /api/chat": fail(504, "AI_TIMEOUT", "AI 응답 시간이 초과되었습니다.", "9b2f6d0e-1c4a-4f3e-8a7b-123456789abc"),
    });
    renderApp("/chat");
    const textarea = (await screen.findByLabelText("질문")) as HTMLTextAreaElement;
    await user.type(textarea, "keep me");
    await user.click(screen.getByRole("button", { name: "전송" }));
    expect(await screen.findByText("AI 응답 시간이 초과되었습니다.")).toBeTruthy();
    expect(screen.getByTestId("request-id").textContent).toBe("9b2f6d0e-1c4a-4f3e-8a7b-123456789abc");
    expect(screen.getByRole("button", { name: "복사" })).toBeTruthy();
    expect(textarea.value).toBe("keep me");
    expect(textarea.disabled).toBe(false);
    await new Promise((r) => setTimeout(r, 20));
    expect(calls.filter((c) => c.path === "/api/chat")).toHaveLength(1);
  });

  it("blocks whitespace-only questions without calling the server", async () => {
    const user = userEvent.setup();
    const { calls } = mockFetch({ "GET /api/auth/me": ME, "GET /api/me/chats": ok({ items: [], next_cursor: null }) });
    renderApp("/chat");
    const textarea = await screen.findByLabelText("질문");
    await user.type(textarea, "   ");
    await user.click(screen.getByRole("button", { name: "전송" }));
    expect(screen.getByText("질문을 입력해 주세요.")).toBeTruthy();
    expect(calls.filter((c) => c.path === "/api/chat")).toHaveLength(0);
  });

  it("a 401 from POST /api/chat resets auth and redirects to login", async () => {
    const user = userEvent.setup();
    mockFetch({ "GET /api/auth/me": ME, "GET /api/me/chats": ok({ items: [], next_cursor: null }), "POST /api/chat": UNAUTH });
    renderApp("/chat");
    await user.type(await screen.findByLabelText("질문"), "hello");
    await user.click(screen.getByRole("button", { name: "전송" }));
    expect(await screen.findByRole("heading", { name: "로그인" })).toBeTruthy();
    expect(currentPath.value).toBe("/login");
    expect(screen.getByRole("status").textContent).toContain("로그인이 필요합니다");
  });
});

describe("history", () => {
  it("shows the empty state", async () => {
    mockFetch({ "GET /api/auth/me": ME, "GET /api/me/chats": ok({ items: [], next_cursor: null }) });
    renderApp("/chat");
    expect(await screen.findByText("대화 이력이 없습니다.")).toBeTruthy();
    expect(screen.queryByRole("button", { name: "이전 대화 더 보기" })).toBeNull();
  });

  it("loads more with before_id=next_cursor and merges without duplicate chat_id", async () => {
    const user = userEvent.setup();
    const { calls } = mockFetch({
      "GET /api/auth/me": ME,
      "GET /api/me/chats": [
        ok({ items: [chat(105), chat(103)], next_cursor: 103 }),
        // Overlapping record 103 must not be duplicated.
        ok({ items: [chat(103), chat(101), chat(97)], next_cursor: null }),
      ],
    });
    renderApp("/chat");
    const history = await screen.findByRole("region", { name: "대화 이력" });
    await within(history).findByText("question 105");
    await user.click(within(history).getByRole("button", { name: "이전 대화 더 보기" }));
    await within(history).findByText("question 97");

    const listCalls = calls.filter((c) => c.path === "/api/me/chats");
    expect(listCalls).toHaveLength(2);
    expect(listCalls[0]?.search.get("before_id")).toBeNull();
    expect(listCalls[0]?.search.get("limit")).toBe("20");
    expect(listCalls[1]?.search.get("before_id")).toBe("103");

    const titles = within(history)
      .getAllByRole("listitem")
      .map((li) => li.querySelector(".lu-history__title")?.textContent);
    expect(titles).toEqual(["question 105", "question 103", "question 101", "question 97"]);
    expect(within(history).queryByRole("button", { name: "이전 대화 더 보기" })).toBeNull();
  });

  it("shows an error state with request id when history fails", async () => {
    mockFetch({ "GET /api/auth/me": ME, "GET /api/me/chats": fail(500, "DB_ERROR", "데이터 처리 중 오류가 발생했습니다.", "rid-hist") });
    renderApp("/chat");
    expect(await screen.findByText("데이터 처리 중 오류가 발생했습니다.")).toBeTruthy();
    expect(screen.getByTestId("request-id").textContent).toBe("rid-hist");
    expect(screen.getByRole("button", { name: "다시 시도" })).toBeTruthy();
  });
});

describe("logout", () => {
  it("POSTs /api/auth/logout with no body and returns to login", async () => {
    const user = userEvent.setup();
    const { calls } = mockFetch({
      "GET /api/auth/me": ME,
      "GET /api/me/chats": ok({ items: [], next_cursor: null }),
      "POST /api/auth/logout": ok(null),
    });
    renderApp("/chat");
    await user.click(await screen.findByRole("button", { name: "로그아웃" }));
    expect(await screen.findByRole("heading", { name: "로그인" })).toBeTruthy();
    expect(currentPath.value).toBe("/login");
    const logout = calls.filter((c) => c.path === "/api/auth/logout");
    expect(logout).toHaveLength(1);
    expect(logout[0]?.body).toBeUndefined();
    expect(screen.getByText("로그아웃되었습니다.")).toBeTruthy();
  });
});
