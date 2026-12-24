import { useRef, useState } from "react";
import { Link, useLocation, useNavigate } from "react-router-dom";
import { Button, ErrorBanner, Form, Notice, TextField } from "@lumen/ui";
import { api } from "../api/client";
import { useAuth } from "../auth/AuthContext";
import { text } from "../lib/messages";
import { validatePassword, validateUsername } from "../lib/validation";
import { toDisplayError, type DisplayError } from "./authErrors";

interface LoginLocationState {
  notice?: string;
}

export function LoginPage() {
  const auth = useAuth();
  const navigate = useNavigate();
  const location = useLocation();
  const routeNotice = (location.state as LoginLocationState | null)?.notice ?? null;
  const notice = routeNotice ?? auth.notice;

  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [fieldErrors, setFieldErrors] = useState<{ username?: string | null; password?: string | null }>({});
  const [error, setError] = useState<DisplayError | null>(auth.checkError ? { message: auth.checkError, requestId: null } : null);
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
      const { data } = await api.login({ username, password });
      auth.signedIn(data);
      navigate("/chat", { replace: true });
    } catch (err) {
      setError(toDisplayError(err));
      setSubmitting(false);
    } finally {
      inFlight.current = false;
    }
  };

  return (
    <Form title={text.loginTitle} onSubmit={() => void submit()} submitting={submitting} aria-label={text.loginTitle}>
      {notice ? <Notice tone={routeNotice ? "success" : "info"}>{notice}</Notice> : null}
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
        autoComplete="current-password"
        value={password}
        onChange={(e) => setPassword(e.target.value)}
        error={fieldErrors.password}
        disabled={submitting}
        required
      />
      <Button type="submit" busy={submitting}>
        {submitting ? text.loggingIn : text.loginSubmit}
      </Button>
      <p>
        <Link to="/register">{text.toRegister}</Link>
      </p>
    </Form>
  );
}
