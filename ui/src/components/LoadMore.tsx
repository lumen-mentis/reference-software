import { Button } from "./Button";

export interface LoadMoreProps {
  onLoadMore: () => void;
  loading?: boolean;
  label?: string;
  loadingLabel?: string;
}

export function LoadMore({ onLoadMore, loading = false, label = "Load more", loadingLabel = "Loading…" }: LoadMoreProps) {
  return (
    <div className="lu-load-more">
      <Button variant="secondary" onClick={() => (loading ? undefined : onLoadMore())} busy={loading}>
        {loading ? loadingLabel : label}
      </Button>
    </div>
  );
}
