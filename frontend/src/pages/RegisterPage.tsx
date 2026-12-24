import { useRef, useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { Button, ErrorBanner, Form, TextField } from "@lumen/ui";
import { api, isApiError } from "../api/client";
import { text } from "../lib/messages";
import { validatePassword, validateUsername } from "../lib/validation";
import { toDisplayError, type DisplayError } from "./authErrors";

export function RegisterPage() {
  const navigate = useNavigate();
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [fieldErrors, setFieldErrors] = useState<{ username?: string | null; password?: string | null }>({});
  const [error, setError] = useState<DisplayError | null>(null);
  const [submitting, setSubmitting] = useState(false);
  const inFlight = useRef(false);

  const submit = async () => {
    if (inFlight.current) return;
    const errors = { username: validateUsername(username), password: validatePassword(password) };
    setFieldErrors(errors);
    if (errors.username || errors.password) return;
    inFlight.current = true;
    setSubmitting(true);
    setError(null);
    try {
      await api.register({ username, password });
      // Registration does not sign in; the user logs in separately.
      navigate("/login", { replace: true, state: { notice: text.registered } });
    } catch (err) {
      if (isApiError(err) && err.code === "USERNAME_EXISTS") {
        setFieldErrors({ username: err.message });
      }
      setError(toDisplayError(err));
      setSubmitting(false);
    } finally {
      inFlight.current = false;
    }
  };

  return (
    <Form title={text.registerTitle} onSubmit={() => void submit()} submitting={submitting} aria-label={text.registerTitle}>
      {error ? (
        <ErrorBanner
          message={error.message}
          requestId={error.requestId}
          requestIdLabel={text.requestId}
          copyLabel={text.copy}
          copiedLabel={text.copied}
        />
      ) : null}
      <TextField
        label={text.username}
        name="username"
        autoComplete="username"
        autoCapitalize="none"
        spellCheck={false}
        hint={text.usernameHint}
        value={username}
        onChange={(e) => setUsername(e.target.value)}
        error={fieldErrors.username}
        disabled={submitting}
        required
      />
      <TextField
        label={text.password}
        name="password"
        type="password"
        autoComplete="new-password"
        hint={text.passwordHint}
        value={password}
        onChange={(e) => setPassword(e.target.value)}
        error={fieldErrors.password}
        disabled={submitting}
        required
      />
      <Button type="submit" busy={submitting}>
        {submitting ? text.registering : text.registerSubmit}
      </Button>
      <p>
        <Link to="/login">{text.toLogin}</Link>
      </p>
    </Form>
  );
}
