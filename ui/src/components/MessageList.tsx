import type { ReactNode } from "react";
import { ChatBubble, type ChatRole } from "./ChatBubble";

export interface MessageItem {
  id: string;
  role: ChatRole;
  text: string;
  label?: string;
  meta?: string;
}

export interface MessageListProps {
  messages: MessageItem[];
  /** Accessible name for the conversation region. */
  label?: string;
  /** Rendered when there are no messages. */
  empty?: ReactNode;
  /** Rendered after the last message (e.g. a loading indicator). */
  footer?: ReactNode;
}

export function MessageList({ messages, label = "Conversation", empty, footer }: MessageListProps) {
  return (
    <section className="lu-message-list" aria-label={label}>
      {messages.length === 0 && empty ? <div className="lu-message-list__empty">{empty}</div> : null}
      <ol className="lu-message-list__items" role="log" aria-live="polite" aria-relevant="additions">
        {messages.map((message) => (
          <li key={message.id} className={`lu-message-list__item lu-message-list__item--${message.role}`}>
            <ChatBubble role={message.role} text={message.text} label={message.label} meta={message.meta} />
          </li>
        ))}
      </ol>
      {footer ? <div className="lu-message-list__footer">{footer}</div> : null}
    </section>
  );
}
