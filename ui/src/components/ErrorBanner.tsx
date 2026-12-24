import { useState } from "react";

export interface ErrorBannerProps {
  message: string;
  /** Optional support reference (e.g. a request ID) shown and copyable. */
  requestId?: string | null;
  requestIdLabel?: string;
  copyLabel?: string;
  copiedLabel?: string;
  onDismiss?: () => void;
  dismissLabel?: string;
  /** Injected clipboard writer, defaults to navigator.clipboard when available. */
  copyText?: (text: string) => Promise<void>;
}

function defaultCopy(text: string): Promise<void> {
  if (typeof navigator !== "undefined" && navigator.clipboard?.writeText) {
    return navigator.clipboard.writeText(text);
  }
  return Promise.reject(new Error("Clipboard unavailable"));
}

export function ErrorBanner({
  message,
  requestId,
  requestIdLabel = "Request ID",
  copyLabel = "Copy",
  copiedLabel = "Copied",
  onDismiss,
  dismissLabel = "Dismiss",
  copyText = defaultCopy,
}: ErrorBannerProps) {
  const [copied, setCopied] = useState(false);
  const handleCopy = () => {
    if (!requestId) return;
    copyText(requestId).then(
      () => setCopied(true),
      () => setCopied(false),
    );
  };
  return (
    <div className="lu-error-banner" role="alert">
      <p className="lu-error-banner__message">{message}</p>
      {requestId ? (
        <p className="lu-error-banner__meta">
          <span>{requestIdLabel}: </span>
          <code className="lu-error-banner__code" data-testid="request-id">
            {requestId}
          </code>{" "}
          <button type="button" className="lu-link-button" onClick={handleCopy}>
            {copied ? copiedLabel : copyLabel}
          </button>
        </p>
      ) : null}
      {onDismiss ? (
        <button type="button" className="lu-link-button lu-error-banner__dismiss" onClick={onDismiss}>
          {dismissLabel}
        </button>
      ) : null}
    </div>
  );
}
