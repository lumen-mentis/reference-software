import { useRef, useState } from "react";
import { Navigate, Route, Routes, useNavigate } from "react-router-dom";
import { AppShell, Button, ErrorBanner } from "@lumen/ui";
import { api } from "./api/client";
import { useAuth } from "./auth/AuthContext";
import { PublicOnly, RequireAuth, RootRedirect } from "./auth/guards";
import { publicProfile } from "./lib/profile";
import { text } from "./lib/messages";
import { ChatPage } from "./pages/ChatPage";
import { LoginPage } from "./pages/LoginPage";
import { RegisterPage } from "./pages/RegisterPage";
import { isUnauthorized, toDisplayError, type DisplayError } from "./pages/authErrors";

function HeaderActions() {
  const auth = useAuth();
  const navigate = useNavigate();
  const [loggingOut, setLoggingOut] = useState(false);
  const [error, setError] = useState<DisplayError | null>(null);
  const inFlight = useRef(false);

  if (auth.status !== "authenticated" || !auth.user) return null;

  const logout = async () => {
    if (inFlight.current) return;
    inFlight.current = true;
    setLoggingOut(true);
    setError(null);
    try {
      await api.logout();
      auth.signedOut(text.loggedOut);
      navigate("/login", { replace: true });
    } catch (err) {
      if (isUnauthorized(err)) {
        // Session already gone on the server: treat as logged out.
        auth.signedOut(text.loginRequired);
        navigate("/login", { replace: true });
      } else {
        setError(toDisplayError(err));
      }
    } finally {
      inFlight.current = false;
      setLoggingOut(false);
    }
  };

  return (
    <>
      <span className="app-user">
        {auth.user.username}
      </span>
      <Button variant="secondary" onClick={() => void logout()} busy={loggingOut}>
        {loggingOut ? text.loggingOut : text.logout}
      </Button>
      {error ? (
        <div className="app-header-error">
          <ErrorBanner
            message={error.message}
            requestId={error.requestId}
            requestIdLabel={text.requestId}
            copyLabel={text.copy}
            copiedLabel={text.copied}
            dismissLabel={text.dismiss}
            onDismiss={() => setError(null)}
          />
        </div>
      ) : null}
    </>
  );
}

export function App() {
  return (
    <AppShell
      title={publicProfile.name}
      subtitle={publicProfile.description || undefined}
      actions={<HeaderActions />}
      footer={<p className="app-ai-notice">{text.aiNotice}</p>}
      skipLinkLabel={text.skipToContent}
    >
      <Routes>
        <Route path="/" element={<RootRedirect />} />
        <Route
          path="/login"
          element={
            <PublicOnly>
              <LoginPage />
            </PublicOnly>
          }
        />
        <Route
          path="/register"
          element={
            <PublicOnly>
              <RegisterPage />
            </PublicOnly>
          }
        />
        <Route
          path="/chat"
          element={
            <RequireAuth>
              <ChatPage />
            </RequireAuth>
          }
        />
        <Route path="/history" element={<Navigate to="/chat" replace />} />
        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>
    </AppShell>
  );
}
