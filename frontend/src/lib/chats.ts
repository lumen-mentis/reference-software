import type { Chat } from "../api/types";

/** Merge chat pages by chat_id (no duplicates), newest first (id DESC). */
export function mergeChats(existing: readonly Chat[], incoming: readonly Chat[]): Chat[] {
  const byId = new Map<number, Chat>();
  for (const chat of existing) byId.set(chat.chat_id, chat);
  for (const chat of incoming) if (!byId.has(chat.chat_id)) byId.set(chat.chat_id, chat);
  return Array.from(byId.values()).sort((a, b) => b.chat_id - a.chat_id);
}

export function formatTimestamp(iso: string): string {
  const date = new Date(iso);
  if (Number.isNaN(date.getTime())) return iso;
  return date.toLocaleString();
}
