import { render, screen } from "@testing-library/react";
import { describe, it, expect } from "vitest";
import App from "./App";

describe("App", () => {
  it("renders navigation buttons for all pages", () => {
    render(<App />);
    for (const label of ["Dashboard", "Resume", "Jobs", "Applications", "Cold Email", "Activity Log"]) {
      expect(screen.getByText(label)).toBeTruthy();
    }
  });

  it("renders the Dashboard page by default", () => {
    render(<App />);
    expect(screen.getByText("Overview")).toBeTruthy();
  });
});
