import { createContext, useCallback, useContext, useEffect, useMemo, useState, type ReactNode } from "react";
import { api, isApiError } from "../api/client";
import type { User } from "../api/types";
import { text } from "../lib/messages";

export type AuthStatus = "checking" | "authenticated" | "anonymous";

export interface AuthState {
  status: AuthStatus;
  user: User | null;
  /** Notice to show on the login screen (e.g. session expired). */
  notice: string | null;
  /** Error from the initial session check other than 401 (e.g. network). */
  checkError: string | null;
}

export interface AuthContextValue extends AuthState {
  signedIn: (user: User) => void;
  /** Reset auth state (after logout or any 401) with an optional notice for the login screen. */
  signedOut: (notice?: string | null) => void;
  clearNotice: () => void;
  recheck: () => void;
}

const AuthContext = createContext<AuthContextValue | null>(null);

export function AuthProvider({ children }: { children: ReactNode }) {
  const [state, setState] = useState<AuthState>({ status: "checking", user: null, notice: null, checkError: null });
  const [checkToken, setCheckToken] = useState(0);

  useEffect(() => {
    let active = true;
    api.me().then(
      ({ data }) => {
        if (active) setState({ status: "authenticated", user: data, notice: null, checkError: null });
      },
      (error: unknown) => {
        if (!active) return;
        if (isApiError(error) && error.status === 401) {
          setState({ status: "anonymous", user: null, notice: text.loginRequired, checkError: null });
        } else {
          const message = isApiError(error) ? error.message : "로그인 상태를 확인할 수 없습니다.";
          setState({ status: "anonymous", user: null, notice: null, checkError: message });
        }
      },
    );
    return () => {
      active = false;
    };
  }, [checkToken]);

  const signedIn = useCallback((user: User) => {
    setState({ status: "authenticated", user, notice: null, checkError: null });
  }, []);
  const signedOut = useCallback((notice: string | null = null) => {
    setState({ status: "anonymous", user: null, notice, checkError: null });
  }, []);
  const clearNotice = useCallback(() => setState((prev) => ({ ...prev, notice: null, checkError: null })), []);
  const recheck = useCallback(() => {
    setState({ status: "checking", user: null, notice: null, checkError: null });
    setCheckToken((n) => n + 1);
  }, []);

  const value = useMemo<AuthContextValue>(
    () => ({ ...state, signedIn, signedOut, clearNotice, recheck }),
    [state, signedIn, signedOut, clearNotice, recheck],
  );
  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export function useAuth(): AuthContextValue {
  const value = useContext(AuthContext);
  if (!value) throw new Error("useAuth must be used within AuthProvider");
  return value;
}
