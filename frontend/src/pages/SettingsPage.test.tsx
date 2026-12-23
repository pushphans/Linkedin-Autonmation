import { render, screen, fireEvent, waitFor } from "@testing-library/react";
import { describe, it, expect } from "vitest";
import { stubFetch, findCall } from "../test/stubFetch";
import SettingsPage from "./SettingsPage";

const responses = {
  "/api/config": { max_applies_per_day: 5, dry_run: false, keywords: ["python", "go"] },
};

const fetchMock = stubFetch(responses);

describe("SettingsPage", () => {
  it("shows the current config", async () => {
    render(<SettingsPage />);
    expect(await screen.findByText("Max applies per day: 5")).toBeTruthy();
    expect(screen.getByText("python")).toBeTruthy();
    expect(screen.getByText("go")).toBeTruthy();
  });

  it("updates config via POST /api/config", async () => {
    render(<SettingsPage />);
    const input = await screen.findByPlaceholderText("Max applies per day");
    fireEvent.change(input, { target: { value: "10" } });
    fireEvent.click(screen.getByText("Save"));
    await waitFor(() => {
      const call = findCall(fetchMock, "/api/config", "POST");
      expect(call).toBeDefined();
      expect(JSON.parse((call![1] as RequestInit).body as string)).toEqual({
        max_applies_per_day: 10,
        dry_run: false,
        keywords: ["python", "go"],
      });
    });
  });
});
