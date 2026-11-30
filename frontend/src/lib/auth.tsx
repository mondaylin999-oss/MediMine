"use client";
import { createContext, useCallback, useContext, useEffect, useState, type ReactNode } from "react";
import { api, warmup } from "./api";

export type User = { id: string; email: string; role: "user" | "reviewer" | "admin"; display_name: string | null; preferred_language: string; store_history: boolean };
type AuthCtx = { user: User | null; token: string | null; ready: boolean; login: (e: string, p: string) => Promise<void>;
  signup: (e: string, p: string, name?: string, lang?: string) => Promise<void>; logout: () => void; refresh: () => Promise<void> };
const Ctx = createContext<AuthCtx>(null as unknown as AuthCtx);

// Access tokens are short-lived and held in sessionStorage. For production, prefer an httpOnly
// cookie session or Supabase Auth (see docs/SECURITY_AND_PRIVACY.md).
export function AuthProvider({ children }: { children: ReactNode }) {
  const [token, setToken] = useState<string | null>(null);
  const [user, setUser] = useState<User | null>(null);
  const [ready, setReady] = useState(false);

  const load = useCallback(async (tk: string | null) => {
    if (!tk) { setUser(null); return; }
    try { setUser(await api<User>("/auth/me", { token: tk })); }
    catch { sessionStorage.removeItem("mm_token"); setToken(null); setUser(null); }
  }, []);

  useEffect(() => { warmup(); const tk = sessionStorage.getItem("mm_token"); setToken(tk); load(tk).finally(() => setReady(true)); }, [load]);

  const accept = (r: { access_token: string; user: User }) => { sessionStorage.setItem("mm_token", r.access_token); setToken(r.access_token); setUser(r.user); };
  const login = async (email: string, password: string) => accept(await api("/auth/login", { method: "POST", body: { email, password } }));
  const signup = async (email: string, password: string, display_name?: string, preferred_language = "en") =>
    accept(await api("/auth/signup", { method: "POST", body: { email, password, display_name, preferred_language } }));
  const logout = () => { sessionStorage.removeItem("mm_token"); setToken(null); setUser(null); };
  return <Ctx.Provider value={{ user, token, ready, login, signup, logout, refresh: () => load(token) }}>{children}</Ctx.Provider>;
}
export const useAuth = () => useContext(Ctx);
