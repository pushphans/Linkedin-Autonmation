import { render, screen } from "@testing-library/react";
import { describe, it, expect } from "vitest";
import { stubFetch } from "../test/stubFetch";
import OutreachPage from "./OutreachPage";

const responses = {
  "/api/outreach/contacts": [
    {
      id: "c1",
      name: "Bob",
      email: "b@acme.com",
      linkedin_url: "https://li/bob",
      company: "Acme",
      source: null,
      found_at: null,
    },
  ],
  "/api/outreach/messages": [
    {
      id: "m1",
      contact_id: "c1",
      channel: "email",
      subject: "Hello",
      body: null,
      status: "sent",
      sent_at: null,
      run_id: null,
      error_message: null,
      to: "hr@acme.com",
    },
  ],
};

stubFetch(responses);

describe("OutreachPage", () => {
  it("lists contacts and messages", async () => {
    render(<OutreachPage />);
    expect(await screen.findByText("Bob")).toBeTruthy();
    expect(screen.getByText("b@acme.com")).toBeTruthy();
    expect(screen.getByText("Hello")).toBeTruthy();
    expect(screen.getByText("sent")).toBeTruthy();
    expect(screen.getByText("hr@acme.com")).toBeTruthy();
  });
});
