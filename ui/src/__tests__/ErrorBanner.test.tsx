import { cleanup, render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { afterEach, describe, expect, it, vi } from "vitest";
import { ErrorBanner } from "../components/ErrorBanner";

afterEach(cleanup);

describe("ErrorBanner", () => {
  it("shows the message and request id and copies it", async () => {
    const user = userEvent.setup();
    const copyText = vi.fn().mockResolvedValue(undefined);
    const id = "3f1b2c4d-0000-4000-8000-000000000001";
    render(<ErrorBanner message="Something failed" requestId={id} copyText={copyText} />);
    expect(screen.getByRole("alert").textContent).toContain("Something failed");
    expect(screen.getByTestId("request-id").textContent).toBe(id);
    await user.click(screen.getByRole("button", { name: "Copy" }));
    expect(copyText).toHaveBeenCalledWith(id);
    expect(await screen.findByRole("button", { name: "Copied" })).toBeTruthy();
  });

  it("omits the request id block when none is given", () => {
    render(<ErrorBanner message="Oops" />);
    expect(screen.queryByTestId("request-id")).toBeNull();
  });
});
