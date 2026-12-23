import { describe, it, expect, vi, beforeEach } from "vitest";
import { api } from "./api";

const fetchMock = vi.fn();

beforeEach(() => {
  vi.stubGlobal("fetch", fetchMock);
});

it("listResumes calls GET /api/resumes", async () => {
  fetchMock.mockResolvedValueOnce({ ok: true, json: async () => [] });
  const data = await api.listResumes();
  expect(data).toEqual([]);
  expect(fetchMock).toHaveBeenCalledTimes(1);
  const [url, init] = fetchMock.mock.calls[0];
  expect(String(url)).toContain("/api/resumes");
  expect(init.method).toBe("GET");
});

it("createResume posts to /api/resumes", async () => {
  fetchMock.mockResolvedValueOnce({ ok: true, json: async () => ({ id: "1" }) });
  await api.createResume({ file_name: "r.pdf" });
  const [url, init] = fetchMock.mock.calls[0];
  expect(String(url)).toContain("/api/resumes");
  expect(init.method).toBe("POST");
  expect(JSON.parse(init.body)).toEqual({ file_name: "r.pdf" });
});
