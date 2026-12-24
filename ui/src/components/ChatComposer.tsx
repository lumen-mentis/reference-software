import { useId, type FormEvent, type KeyboardEvent, type Ref } from "react";

export interface ChatComposerProps {
  /** Controlled value; the parent keeps it (e.g. on error the text stays). */
  value: string;
  onChange: (value: string) => void;
  onSubmit: () => void;
  /** While true, the textarea and button are disabled and submit is ignored. */
  submitting?: boolean;
  label?: string;
  placeholder?: string;
  submitLabel?: string;
  submittingLabel?: string;
  /** Validation message for the current value. */
  error?: string | null;
  /** Optional hint (e.g. keyboard usage or length limit). */
  hint?: string;
  maxLength?: number;
  /** Optional ref to the textarea, e.g. to restore focus after sending. */
  textareaRef?: Ref<HTMLTextAreaElement>;
}

export function ChatComposer({
  value,
  onChange,
  onSubmit,
  submitting = false,
  label = "Message",
  placeholder,
  submitLabel = "Send",
  submittingLabel = "Sending…",
  error,
  hint = "Enter to send, Shift+Enter for a new line.",
  maxLength,
  textareaRef,
}: ChatComposerProps) {
  const id = useId();
  const fieldId = `lu-composer-${id}`;
  const hintId = `${fieldId}-hint`;
  const errorId = `${fieldId}-error`;

  const submit = () => {
    if (submitting) return;
    onSubmit();
  };

  const handleSubmit = (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    submit();
  };

  const handleKeyDown = (event: KeyboardEvent<HTMLTextAreaElement>) => {
    if (event.key !== "Enter" || event.shiftKey) return;
    // Do not submit while an IME composition (e.g. Korean/Japanese input) is active.
    if (event.nativeEvent.isComposing || event.keyCode === 229) return;
    event.preventDefault();
    submit();
  };

  return (
    <form className="lu-composer" onSubmit={handleSubmit} noValidate aria-busy={submitting || undefined}>
      <label className="lu-composer__label" htmlFor={fieldId}>
        {label}
      </label>
      <div className="lu-composer__row">
        <textarea
          ref={textareaRef}
          id={fieldId}
          className="lu-composer__input"
          value={value}
          onChange={(event) => onChange(event.target.value)}
          onKeyDown={handleKeyDown}
          disabled={submitting}
          placeholder={placeholder}
          rows={3}
          maxLength={maxLength}
          aria-invalid={error ? true : undefined}
          aria-describedby={[hint ? hintId : "", error ? errorId : ""].filter(Boolean).join(" ") || undefined}
        />
        <button type="submit" className="lu-button lu-button--primary lu-composer__submit" disabled={submitting} aria-busy={submitting || undefined}>
          {submitting ? submittingLabel : submitLabel}
        </button>
      </div>
      {hint ? (
        <p id={hintId} className="lu-composer__hint">
          {hint}
        </p>
      ) : null}
      {error ? (
        <p id={errorId} className="lu-field__error" role="alert">
          {error}
        </p>
      ) : null}
    </form>
  );
}
