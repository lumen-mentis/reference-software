import type { ReactNode } from "react";

export interface AppShellProps {
  title: string;
  subtitle?: string;
  /** Right-aligned header content, e.g. user name and actions. */
  actions?: ReactNode;
  /** Small footer note. */
  footer?: ReactNode;
  children: ReactNode;
  skipLinkLabel?: string;
}

export function AppShell({ title, subtitle, actions, footer, children, skipLinkLabel = "Skip to content" }: AppShellProps) {
  return (
    <div className="lu-shell">
      <a className="lu-skip-link" href="#lu-main">
        {skipLinkLabel}
      </a>
      <header className="lu-shell__header">
        <div className="lu-shell__brand">
          <p className="lu-shell__title">{title}</p>
          {subtitle ? <p className="lu-shell__subtitle">{subtitle}</p> : null}
        </div>
        {actions ? <div className="lu-shell__actions">{actions}</div> : null}
      </header>
      <main id="lu-main" className="lu-shell__main" tabIndex={-1}>
        {children}
      </main>
      {footer ? <footer className="lu-shell__footer">{footer}</footer> : null}
    </div>
  );
}
