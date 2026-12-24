import { cleanup, render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { afterEach, describe, expect, it, vi } from "vitest";
import { HistoryList } from "../components/HistoryList";

afterEach(cleanup);

describe("HistoryList", () => {
  it("shows the empty state when there are no items", () => {
    render(<HistoryList items={[]} emptyTitle="No items" />);
    expect(screen.getByText("No items")).toBeTruthy();
    expect(screen.queryByRole("list")).toBeNull();
  });

  it("calls onLoadMore when the load-more button is clicked", async () => {
    const user = userEvent.setup();
    const onLoadMore = vi.fn();
    render(<HistoryList items={[{ id: 1, title: "q" }]} hasMore onLoadMore={onLoadMore} />);
    await user.click(screen.getByRole("button", { name: "Load more" }));
    expect(onLoadMore).toHaveBeenCalledTimes(1);
  });

  it("hides load-more when there are no more pages and disables while loading", () => {
    const { rerender } = render(<HistoryList items={[{ id: 1, title: "q" }]} hasMore={false} onLoadMore={() => {}} />);
    expect(screen.queryByRole("button")).toBeNull();
    rerender(<HistoryList items={[{ id: 1, title: "q" }]} hasMore loadingMore onLoadMore={() => {}} />);
    expect(screen.getByRole("button")).toHaveProperty("disabled", true);
  });

  it("renders item text as plain text", () => {
    const { container } = render(<HistoryList items={[{ id: 1, title: "<b>x</b>" }]} />);
    expect(container.querySelector("b")).toBeNull();
    expect(screen.getByText("<b>x</b>")).toBeTruthy();
  });
});
