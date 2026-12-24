import { cleanup, fireEvent, render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { useState } from "react";
import { afterEach, describe, expect, it, vi } from "vitest";
import { ChatComposer } from "../components/ChatComposer";

afterEach(cleanup);

function Harness({ onSubmit, submitting = false, initial = "" }: { onSubmit: (value: string) => void; submitting?: boolean; initial?: string }) {
  const [value, setValue] = useState(initial);
  return <ChatComposer value={value} onChange={setValue} onSubmit={() => onSubmit(value)} submitting={submitting} label="Question" />;
}

describe("ChatComposer", () => {
  it("disables textarea and button while submitting and never calls onSubmit", async () => {
    const onSubmit = vi.fn();
    render(<Harness onSubmit={onSubmit} submitting initial="hello" />);
    const textarea = screen.getByLabelText("Question");
    const button = screen.getByRole("button");
    expect(textarea).toHaveProperty("disabled", true);
    expect(button).toHaveProperty("disabled", true);
    fireEvent.click(button);
    fireEvent.keyDown(textarea, { key: "Enter" });
    fireEvent.submit(button.closest("form")!);
    expect(onSubmit).not.toHaveBeenCalled();
  });

  it("does not call onSubmit twice when parent switches to submitting", async () => {
    const user = userEvent.setup();
    const onSubmit = vi.fn();
    function Parent() {
      const [value, setValue] = useState("hi");
      const [submitting, setSubmitting] = useState(false);
      return (
        <ChatComposer
          value={value}
          onChange={setValue}
          submitting={submitting}
          onSubmit={() => {
            onSubmit();
            setSubmitting(true);
          }}
        />
      );
    }
    render(<Parent />);
    const button = screen.getByRole("button", { name: "Send" });
    await user.click(button);
    await user.click(button);
    fireEvent.submit(button.closest("form")!);
    expect(onSubmit).toHaveBeenCalledTimes(1);
    expect(screen.getByRole("button").textContent).toBe("Sending…");
  });

  it("submits on Enter and inserts a newline on Shift+Enter", async () => {
    const user = userEvent.setup();
    const onSubmit = vi.fn();
    render(<Harness onSubmit={onSubmit} />);
    const textarea = screen.getByLabelText("Question") as HTMLTextAreaElement;
    await user.type(textarea, "line 1");
    await user.keyboard("{Shift>}{Enter}{/Shift}");
    await user.type(textarea, "line 2");
    expect(onSubmit).not.toHaveBeenCalled();
    expect(textarea.value).toBe("line 1\nline 2");
    await user.keyboard("{Enter}");
    expect(onSubmit).toHaveBeenCalledTimes(1);
    expect(onSubmit).toHaveBeenCalledWith("line 1\nline 2");
    // The component never clears the value; the parent decides.
    expect(textarea.value).toBe("line 1\nline 2");
  });

  it("does not submit on Enter during IME composition", () => {
    const onSubmit = vi.fn();
    render(<Harness onSubmit={onSubmit} initial="한" />);
    fireEvent.keyDown(screen.getByLabelText("Question"), { key: "Enter", isComposing: true });
    expect(onSubmit).not.toHaveBeenCalled();
  });

  it("shows a validation error", () => {
    render(<ChatComposer value="" onChange={() => {}} onSubmit={() => {}} error="Required" />);
    expect(screen.getByRole("alert").textContent).toBe("Required");
  });
});
