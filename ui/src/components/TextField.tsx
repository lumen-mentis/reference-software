import { useId, type InputHTMLAttributes } from "react";

export interface TextFieldProps extends Omit<InputHTMLAttributes<HTMLInputElement>, "id"> {
  label: string;
  /** Field-level error message; when set, the field is marked invalid. */
  error?: string | null;
  /** Optional helper text shown under the field. */
  hint?: string;
  id?: string;
}

export function TextField({ label, error, hint, id, className, ...rest }: TextFieldProps) {
  const generatedId = useId();
  const fieldId = id ?? `lu-field-${generatedId}`;
  const hintId = hint ? `${fieldId}-hint` : undefined;
  const errorId = error ? `${fieldId}-error` : undefined;
  const describedBy = [hintId, errorId].filter(Boolean).join(" ") || undefined;
  return (
    <div className={["lu-field", error ? "lu-field--invalid" : "", className].filter(Boolean).join(" ")}>
      <label className="lu-field__label" htmlFor={fieldId}>
        {label}
      </label>
      <input
        {...rest}
        id={fieldId}
        className="lu-field__input"
        aria-invalid={error ? true : undefined}
        aria-describedby={describedBy}
      />
      {hint ? (
        <p id={hintId} className="lu-field__hint">
          {hint}
        </p>
      ) : null}
      {error ? (
        <p id={errorId} className="lu-field__error" role="alert">
          {error}
        </p>
      ) : null}
    </div>
  );
}
