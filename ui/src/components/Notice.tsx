import type { ReactNode } from "react";

export interface NoticeProps {
  children: ReactNode;
  tone?: "info" | "success";
}

/** Non-error status message announced politely to assistive technology. */
export function Notice({ children, tone = "info" }: NoticeProps) {
  return (
    <div className={`lu-notice lu-notice--${tone}`} role="status" aria-live="polite">
      {children}
    </div>
  );
}
