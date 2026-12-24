import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import { ChatComposer, ErrorBanner, HistoryList, LoadingIndicator, MessageList, type HistoryItem, type MessageItem } from "@lumen/ui";
import { api } from "../api/client";
import type { Chat } from "../api/types";
import { useAuth } from "../auth/AuthContext";
import { formatTimestamp, mergeChats } from "../lib/chats";
import { text } from "../lib/messages";
import { validateQuestion } from "../lib/validation";
import { isUnauthorized, toDisplayError, type DisplayError } from "./authErrors";

export const HISTORY_PAGE_SIZE = 20;

type HistoryStatus = "loading" | "ready" | "error";

function preview(value: string, max = 80): string {
  const single = value.replace(/\s+/g, " ").trim();
  return single.length > max ? `${single.slice(0, max)}…` : single;
}

export function ChatPage() {
  const { signedOut } = useAuth();

  // Committed chats as returned by the server, newest first (chat_id DESC), unique by chat_id.
  const [chats, setChats] = useState<Chat[]>([]);
  const [nextCursor, setNextCursor] = useState<number | null>(null);
  const [historyStatus, setHistoryStatus] = useState<HistoryStatus>("loading");
  const [historyError, setHistoryError] = useState<DisplayError | null>(null);
  const [loadingMore, setLoadingMore] = useState(false);
  const loadMoreInFlight = useRef(false);

  const [question, setQuestion] = useState("");
  const [questionError, setQuestionError] = useState<string | null>(null);
  const [sending, setSending] = useState(false);
  const [sendError, setSendError] = useState<DisplayError | null>(null);
  const sendInFlight = useRef(false);
  const textareaRef = useRef<HTMLTextAreaElement>(null);
  const endRef = useRef<HTMLDivElement>(null);

  const handleError = useCallback(
    (error: unknown, setter: (value: DisplayError | null) => void) => {
      if (isUnauthorized(error)) {
        signedOut(text.loginRequired);
        return;
      }
      setter(toDisplayError(error));
    },
    [signedOut],
  );

  const loadInitial = useCallback(() => {
    let active = true;
    setHistoryStatus("loading");
    setHistoryError(null);
    api.listChats({ limit: HISTORY_PAGE_SIZE }).then(
      ({ data }) => {
        if (!active) return;
        setChats((prev) => mergeChats(prev, data.items));
        setNextCursor(data.next_cursor);
        setHistoryStatus("ready");
      },
      (error: unknown) => {
        if (!active) return;
        setHistoryStatus("error");
        handleError(error, setHistoryError);
      },
    );
    return () => {
      active = false;
    };
  }, [handleError]);

  useEffect(() => loadInitial(), [loadInitial]);

  const loadMore = async () => {
    if (loadMoreInFlight.current || nextCursor === null) return;
    loadMoreInFlight.current = true;
    setLoadingMore(true);
    setHistoryError(null);
    try {
      const { data } = await api.listChats({ limit: HISTORY_PAGE_SIZE, beforeId: nextCursor });
      setChats((prev) => mergeChats(prev, data.items));
      setNextCursor(data.next_cursor);
    } catch (error) {
      handleError(error, setHistoryError);
    } finally {
      loadMoreInFlight.current = false;
      setLoadingMore(false);
    }
  };

  const send = async () => {
    if (sendInFlight.current) return;
    const validation = validateQuestion(question);
    setQuestionError(validation);
    if (validation) return;
    sendInFlight.current = true;
    setSending(true);
    setSendError(null);
    try {
      const { data } = await api.sendChat(question.trim());
      // Only the committed record returned by the server is shown.
      setChats((prev) => mergeChats(prev, [data]));
      setQuestion("");
    } catch (error) {
      // Keep the typed question; never auto-resend.
      handleError(error, setSendError);
    } finally {
      sendInFlight.current = false;
      setSending(false);
    }
  };

  useEffect(() => {
    if (!sending) textareaRef.current?.focus();
  }, [sending]);

  const newestId = chats[0]?.chat_id;
  useEffect(() => {
    if (newestId !== undefined) endRef.current?.scrollIntoView?.({ block: "end" });
  }, [newestId]);

  const messages = useMemo<MessageItem[]>(
    () =>
      [...chats].reverse().flatMap((chat) => [
        { id: `${chat.chat_id}-q`, role: "user" as const, text: chat.question, label: text.you },
        { id: `${chat.chat_id}-a`, role: "assistant" as const, text: chat.answer, label: text.assistant, meta: formatTimestamp(chat.created_at) },
      ]),
    [chats],
  );

  const historyItems = useMemo<HistoryItem[]>(
    () =>
      chats.map((chat) => ({
        id: chat.chat_id,
        title: preview(chat.question),
        description: preview(chat.answer, 120),
        meta: formatTimestamp(chat.created_at),
      })),
    [chats],
  );

  const errorBanner = (error: DisplayError, onDismiss?: () => void, dismissLabel: string = text.dismiss) => (
    <ErrorBanner
      message={error.message}
      requestId={error.requestId}
      requestIdLabel={text.requestId}
      copyLabel={text.copy}
      copiedLabel={text.copied}
      dismissLabel={dismissLabel}
      onDismiss={onDismiss}
    />
  );

  return (
    <div className="app-chat">
      <section className="app-chat__conversation" aria-label={text.conversation}>
        {historyStatus === "loading" ? <LoadingIndicator label={text.loadingHistory} /> : null}
        <MessageList
          label={text.conversation}
          messages={messages}
          empty={historyStatus === "ready" ? <p className="app-muted">{text.emptyConversation}</p> : undefined}
          footer={sending ? <LoadingIndicator label={text.generating} /> : undefined}
        />
        <div ref={endRef} />
        <div className="app-chat__composer">
          {sendError ? errorBanner(sendError, () => setSendError(null)) : null}
          <ChatComposer
            value={question}
            onChange={(value) => {
              setQuestion(value);
              if (questionError) setQuestionError(null);
            }}
            onSubmit={() => void send()}
            submitting={sending}
            label={text.questionLabel}
            placeholder={text.questionPlaceholder}
            submitLabel={text.send}
            submittingLabel={text.sending}
            hint={text.composerHint}
            error={questionError}
            textareaRef={textareaRef}
          />
        </div>
      </section>
      <aside className="app-chat__history">
        <HistoryList
          heading={text.history}
          items={historyItems}
          emptyTitle={historyStatus === "loading" ? text.loadingHistory : historyStatus === "error" ? text.historyFailed : text.historyEmpty}
          hasMore={historyStatus === "ready" && nextCursor !== null}
          loadingMore={loadingMore}
          onLoadMore={() => void loadMore()}
          loadMoreLabel={text.loadMore}
          loadingMoreLabel={text.loadingMore}
          status={
            historyError
              ? historyStatus === "error"
                ? errorBanner(historyError, () => void loadInitial(), text.retry)
                : errorBanner(historyError, () => setHistoryError(null))
              : null
          }
        />
      </aside>
    </div>
  );
}
