import { render, screen, fireEvent, waitFor } from "@testing-library/react";
import { describe, it, expect } from "vitest";
import { stubFetch, findCall } from "../test/stubFetch";
import ResumePage from "./ResumePage";

const responses = {
  "/api/resumes": [
    { id: "r1", file_name: "a.pdf", file_path: null, content: null, is_active: true },
  ],
};

const fetchMock = stubFetch(responses);

describe("ResumePage", () => {
  it("lists resumes with a set-active action", async () => {
    render(<ResumePage />);
    expect(await screen.findByText("a.pdf")).toBeTruthy();
    expect(screen.getByText("Set active")).toBeTruthy();
  });

  it("creates a resume via POST /api/resumes", async () => {
    render(<ResumePage />);
    fireEvent.change(screen.getByPlaceholderText("File name"), {
      target: { value: "new.pdf" },
    });
    fireEvent.change(screen.getByPlaceholderText("Content"), {
      target: { value: "Hello" },
    });
    fireEvent.click(screen.getByText("Upload"));
    await waitFor(() => {
      const call = findCall(fetchMock, "/api/resumes", "POST");
      expect(call).toBeDefined();
      expect(JSON.parse((call![1] as RequestInit).body as string)).toEqual({
        file_name: "new.pdf",
        content: "Hello",
      });
    });
  });
});
