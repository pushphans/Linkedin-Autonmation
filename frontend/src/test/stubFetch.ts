import { vi } from "vitest";

export function stubFetch(responses: Record<string, unknown>) {
  const fetchMock = vi.fn((url: unknown, init?: unknown) => {
    const u = String(url);
    for (const key of Object.keys(responses)) {
      if (u.includes(key)) {
        return Promise.resolve({ ok: true, json: async () => responses[key] });
      }
    }
    return Promise.resolve({ ok: true, json: async () => ({ status: "ok" }) });
  });
  vi.stubGlobal("fetch", fetchMock);
  return fetchMock;
}

export function findCall(fetchMock: any, urlPart: string, method?: string) {
  return fetchMock.mock.calls.find((call) => {
    if (!String(call[0]).includes(urlPart)) return false;
    if (method && call[1]?.method !== method) return false;
    return true;
  });
}
