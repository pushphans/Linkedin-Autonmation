import { render, screen, fireEvent, waitFor } from "@testing-library/react";
import { describe, it, expect } from "vitest";
import { stubFetch, findCall } from "../test/stubFetch";
import Dashboard from "./Dashboard";

const responses = {
  "/api/resumes": [
    { id: "r1", file_name: "a.pdf", file_path: null, content: null, is_active: true },
  ],
  "/api/jobs": [
    {
      id: "j1",
      title: "Backend Dev",
      company: "Acme",
      url: "u",
      source: null,
      location: "Remote",
      score: 0.9,
      match_reason: "python",
      discovered_at: null,
    },
  ],
  "/api/applications": [
    {
      id: "a1",
      job_id: "j1",
      resume_id: null,
      run_id: null,
      status: "applied",
      applied_at: null,
      error_message: null,
      raw_payload: null,
    },
  ],
  "/api/outreach/messages": [
    {
      id: "m1",
      contact_id: null,
      channel: "email",
      subject: null,
      body: null,
      status: "sent",
      sent_at: null,
      run_id: null,
      error_message: null,
    },
  ],
  "/api/run": { run_id: "run-1" },
};

const fetchMock = stubFetch(responses);

describe("Dashboard", () => {
  it("shows counts from the API", async () => {
    render(<Dashboard />);
    expect(await screen.findByText("Resumes: 1")).toBeTruthy();
    expect(screen.getByText("Jobs found: 1")).toBeTruthy();
    expect(screen.getByText("Applications: 1")).toBeTruthy();
    expect(screen.getByText("Messages sent: 1")).toBeTruthy();
  });

  it("triggers a manual run via POST /api/run", async () => {
    render(<Dashboard />);
    fireEvent.click(screen.getByText("Run now"));
    await waitFor(() => {
      const call = findCall(fetchMock, "/api/run", "POST");
      expect(call).toBeDefined();
      expect(String(call![0])).toContain("/api/run");
      expect(JSON.parse((call![1] as RequestInit).body as string)).toEqual({
        trigger: "manual",
      });
    });
    // Counts are refreshed after the run.
    await waitFor(() => {
      const jobCalls = fetchMock.mock.calls.filter((call) =>
        String(call[0]).includes("/api/jobs")
      );
      expect(jobCalls.length).toBeGreaterThanOrEqual(2);
    });
  });
});
