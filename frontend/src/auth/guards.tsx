import type { ReactNode } from "react";
import { Navigate } from "react-router-dom";
import { LoadingIndicator } from "@lumen/ui";
import { text } from "../lib/messages";
import { useAuth } from "./AuthContext";

/** UI-level convenience guard only; the server enforces authentication. */
export function RequireAuth({ children }: { children: ReactNode }) {
  const auth = useAuth();
  if (auth.status === "checking") return <LoadingIndicator label={text.checkingSession} />;
  if (auth.status !== "authenticated") return <Navigate to="/login" replace />;
  return <>{children}</>;
}

export function PublicOnly({ children }: { children: ReactNode }) {
  const auth = useAuth();
  if (auth.status === "checking") return <LoadingIndicator label={text.checkingSession} />;
  if (auth.status === "authenticated") return <Navigate to="/chat" replace />;
  return <>{children}</>;
}

export function RootRedirect() {
  const auth = useAuth();
  if (auth.status === "checking") return <LoadingIndicator label={text.checkingSession} />;
  return <Navigate to={auth.status === "authenticated" ? "/chat" : "/login"} replace />;
}
