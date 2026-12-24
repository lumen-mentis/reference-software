import type { FormEvent, FormHTMLAttributes, ReactNode } from "react";

export interface FormProps extends Omit<FormHTMLAttributes<HTMLFormElement>, "onSubmit" | "title"> {
  title?: ReactNode;
  /** Called on submit; the native submit event is already prevented. */
  onSubmit: () => void;
  /** While submitting, further submits are ignored. */
  submitting?: boolean;
  children: ReactNode;
}

export function Form({ title, onSubmit, submitting = false, children, className, ...rest }: FormProps) {
  const handleSubmit = (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    if (submitting) return;
    onSubmit();
  };
  return (
    <form
      {...rest}
      className={["lu-form", className].filter(Boolean).join(" ")}
      onSubmit={handleSubmit}
      noValidate
      aria-busy={submitting || undefined}
    >
      {title ? <h1 className="lu-form__title">{title}</h1> : null}
      {children}
    </form>
  );
}
