import { vi } from "vitest";

export interface MockResponse {
  status: number;
  body?: unknown;
  /** Raw text body (for non-JSON tests). */
  raw?: string;
  requestId?: string | null;
}

export interface RecordedCall {
  method: string;
  url: string;
  path: string;
  search: URLSearchParams;
  body: BodyInit | null | undefined;
  init: RequestInit | undefined;
}

type Handler = (call: RecordedCall) => MockResponse | Promise<MockResponse>;

let counter = 0;
export function nextRequestId(): string {
  counter += 1;
  return `00000000-0000-4000-8000-${String(counter).padStart(12, "0")}`;
}

export function ok<T>(data: T, status = 200): MockResponse {
  return { status, body: { success: true, data, error: null } };
}

export function fail(status: number, code: string, message: string, requestId?: string): MockResponse {
  return { status, body: { success: false, data: null, error: { code, message } }, requestId };
}

/** Installs a fetch mock routed by "METHOD /path" keys. Unknown routes fail the test loudly. */
export function mockFetch(routes: Record<string, Handler | MockResponse | MockResponse[]>) {
  const calls: RecordedCall[] = [];
  const queues = new Map<string, MockResponse[]>();
  for (const [key, value] of Object.entries(routes)) if (Array.isArray(value)) queues.set(key, [...value]);

  const fn = vi.fn(async (input: RequestInfo | URL, init?: RequestInit) => {
    const url = typeof input === "string" ? input : input instanceof URL ? input.toString() : input.url;
    const parsed = new URL(url, "http://localhost");
    const method = (init?.method ?? "GET").toUpperCase();
    const call: RecordedCall = { method, url, path: parsed.pathname, search: parsed.searchParams, body: init?.body, init };
    calls.push(call);
    const key = `${method} ${parsed.pathname}`;
    const route = routes[key];
    let response: MockResponse | undefined;
    if (Array.isArray(route)) response = queues.get(key)?.shift();
    else if (typeof route === "function") response = await route(call);
    else response = route;
    if (!response) throw new Error(`Unexpected fetch: ${key}`);
    const requestId = response.requestId === undefined ? nextRequestId() : response.requestId;
    const headers = new Headers({ "Content-Type": "application/json" });
    if (requestId) headers.set("X-Request-ID", requestId);
    const bodyText = response.raw ?? (response.body === undefined ? "" : JSON.stringify(response.body));
    return new Response(bodyText, { status: response.status, headers });
  });
  vi.stubGlobal("fetch", fn);
  return { fn, calls };
}
