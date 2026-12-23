import { render, screen } from "@testing-library/react";
import { describe, it, expect } from "vitest";
import { stubFetch } from "../test/stubFetch";
import ActivityPage from "./ActivityPage";

const responses = {
  "/api/activity": [
    {
      id: 1,
      run_id: null,
      level: "info",
      message: "Run triggered (manual)",
      created_at: null,
    },
  ],
};

stubFetch(responses);

describe("ActivityPage", () => {
  it("lists activity messages", async () => {
    render(<ActivityPage />);
    expect(await screen.findByText("Run triggered (manual)")).toBeTruthy();
  });
});
