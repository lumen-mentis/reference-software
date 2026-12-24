import type { ReactNode } from "react";

export interface EmptyStateProps {
  title: string;
  description?: ReactNode;
}

export function EmptyState({ title, description }: EmptyStateProps) {
  return (
    <div className="lu-empty">
      <p className="lu-empty__title">{title}</p>
      {description ? <p className="lu-empty__description">{description}</p> : null}
    </div>
  );
}
