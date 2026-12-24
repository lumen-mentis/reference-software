export type ChatRole = "user" | "assistant";

export interface ChatBubbleProps {
  role: ChatRole;
  /** Untrusted plain text. Rendered as a text node only, never as HTML. */
  text: string;
  /** Accessible speaker label, e.g. "You" / "Assistant". */
  label?: string;
  /** Optional small metadata line such as a timestamp. */
  meta?: string;
}

export function ChatBubble({ role, text, label, meta }: ChatBubbleProps) {
  return (
    <article className={`lu-bubble lu-bubble--${role}`} aria-label={label}>
      {label ? <p className="lu-bubble__label">{label}</p> : null}
      <p className="lu-bubble__text">{text}</p>
      {meta ? <p className="lu-bubble__meta">{meta}</p> : null}
    </article>
  );
}
