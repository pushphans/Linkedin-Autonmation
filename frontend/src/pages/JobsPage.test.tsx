import { render, screen } from "@testing-library/react";
import { describe, it, expect } from "vitest";
import { stubFetch } from "../test/stubFetch";
import JobsPage from "./JobsPage";

const responses = {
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
};

stubFetch(responses);

describe("JobsPage", () => {
  it("lists jobs with title, company, location and score", async () => {
    render(<JobsPage />);
    expect(await screen.findByText("Backend Dev")).toBeTruthy();
    expect(screen.getByText("Acme")).toBeTruthy();
    expect(screen.getByText("Remote")).toBeTruthy();
    expect(screen.getByText("score: 0.9")).toBeTruthy();
    expect(screen.getByText("python")).toBeTruthy();
  });
});
