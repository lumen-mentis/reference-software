import { cleanup, render, screen } from "@testing-library/react";
import { afterEach, describe, expect, it } from "vitest";
import { ChatBubble } from "../components/ChatBubble";
import { MessageList } from "../components/MessageList";

afterEach(cleanup);

describe("ChatBubble", () => {
  it("renders HTML-like text as literal text without creating elements", () => {
    const payload = "<script>alert(1)</script><img src=x onerror=alert(2)>";
    const { container } = render(<ChatBubble role="assistant" text={payload} />);
    expect(container.querySelector("script")).toBeNull();
    expect(container.querySelector("img")).toBeNull();
    const text = container.querySelector(".lu-bubble__text");
    expect(text?.textContent).toBe(payload);
    expect(text?.children.length).toBe(0);
  });

  it("preserves newlines in the text node", () => {
    const { container } = render(<ChatBubble role="user" text={"line 1\nline 2"} />);
    expect(container.querySelector(".lu-bubble__text")?.textContent).toBe("line 1\nline 2");
  });

  it("MessageList renders messages in the given order", () => {
    render(
      <MessageList
        messages={[
          { id: "1", role: "user", text: "first" },
          { id: "2", role: "assistant", text: "second" },
        ]}
      />,
    );
    const items = screen.getAllByRole("listitem");
    expect(items.map((item) => item.textContent)).toEqual(["first", "second"]);
  });
});
