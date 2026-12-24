import { cleanup, fireEvent, render, screen } from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";
import { Form } from "../components/Form";
import { TextField } from "../components/TextField";
import { Button } from "../components/Button";

afterEach(cleanup);

describe("Form and TextField", () => {
  it("associates label and error with the input", () => {
    render(<TextField label="Name" error="Too short" />);
    const input = screen.getByLabelText("Name");
    expect(input.getAttribute("aria-invalid")).toBe("true");
    const describedBy = input.getAttribute("aria-describedby") ?? "";
    expect(document.getElementById(describedBy)?.textContent).toBe("Too short");
  });

  it("ignores submits while submitting", () => {
    const onSubmit = vi.fn();
    const { rerender, container } = render(
      <Form onSubmit={onSubmit} submitting>
        <Button type="submit">Go</Button>
      </Form>,
    );
    fireEvent.submit(container.querySelector("form")!);
    expect(onSubmit).not.toHaveBeenCalled();
    rerender(
      <Form onSubmit={onSubmit}>
        <Button type="submit">Go</Button>
      </Form>,
    );
    fireEvent.submit(container.querySelector("form")!);
    expect(onSubmit).toHaveBeenCalledTimes(1);
  });
});
