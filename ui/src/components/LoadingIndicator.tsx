export interface LoadingIndicatorProps {
  label?: string;
  /** Inline renders a compact indicator inside text flow. */
  inline?: boolean;
}

export function LoadingIndicator({ label = "Loading…", inline = false }: LoadingIndicatorProps) {
  return (
    <div
      className={["lu-loading", inline ? "lu-loading--inline" : ""].filter(Boolean).join(" ")}
      role="status"
      aria-live="polite"
    >
      <span className="lu-loading__spinner" aria-hidden="true" />
      <span className="lu-loading__label">{label}</span>
    </div>
  );
}
