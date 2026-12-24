import { render, screen } from "@testing-library/react";
import { describe, it, expect } from "vitest";
import { stubFetch } from "../test/stubFetch";
import ApplicationsPage from "./ApplicationsPage";

const responses = {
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
};

stubFetch(responses);

describe("ApplicationsPage", () => {
  it("lists applications with status", async () => {
    render(<ApplicationsPage />);
    expect(await screen.findByText("applied")).toBeTruthy();
    expect(screen.getByText("j1")).toBeTruthy();
  });
});
