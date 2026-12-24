import type { ReactNode } from "react";
import { EmptyState } from "./EmptyState";
import { LoadMore } from "./LoadMore";

export interface HistoryItem {
  id: string | number;
  /** Primary text (untrusted, rendered as plain text). */
  title: string;
  /** Secondary text (untrusted, rendered as plain text). */
  description?: string;
  meta?: string;
}

export interface HistoryListProps {
  items: HistoryItem[];
  heading?: string;
  hasMore?: boolean;
  loadingMore?: boolean;
  onLoadMore?: () => void;
  loadMoreLabel?: string;
  loadingMoreLabel?: string;
  emptyTitle?: string;
  emptyDescription?: ReactNode;
  /** Optional slot (e.g. an ErrorBanner) rendered above the load-more control. */
  status?: ReactNode;
  onSelect?: (id: HistoryItem["id"]) => void;
}

export function HistoryList({
  items,
  heading = "History",
  hasMore = false,
  loadingMore = false,
  onLoadMore,
  loadMoreLabel,
  loadingMoreLabel,
  emptyTitle = "Nothing here yet",
  emptyDescription,
  status,
  onSelect,
}: HistoryListProps) {
  return (
    <section className="lu-history" aria-label={heading}>
      <h2 className="lu-history__heading">{heading}</h2>
      {items.length === 0 ? (
        <EmptyState title={emptyTitle} description={emptyDescription} />
      ) : (
        <ul className="lu-history__items">
          {items.map((item) => {
            const content = (
              <>
                <span className="lu-history__title">{item.title}</span>
                {item.description ? <span className="lu-history__description">{item.description}</span> : null}
                {item.meta ? <span className="lu-history__meta">{item.meta}</span> : null}
              </>
            );
            return (
              <li key={item.id} className="lu-history__item">
                {onSelect ? (
                  <button type="button" className="lu-history__select" onClick={() => onSelect(item.id)}>
                    {content}
                  </button>
                ) : (
                  <div className="lu-history__static">{content}</div>
                )}
              </li>
            );
          })}
        </ul>
      )}
      {status}
      {hasMore && onLoadMore ? (
        <LoadMore onLoadMore={onLoadMore} loading={loadingMore} label={loadMoreLabel} loadingLabel={loadingMoreLabel} />
      ) : null}
    </section>
  );
}
