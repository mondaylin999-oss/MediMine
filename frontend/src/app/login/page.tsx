"use client";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { useEffect, useState } from "react";
import { Button, Card, ErrorState, Notice } from "@/components/ui";
import { useAuth } from "@/lib/auth";
import { useI18n } from "@/lib/i18n";

export default function Login() {
  const { t } = useI18n(); const { login } = useAuth(); const r = useRouter();
  const [email, setEmail] = useState(""); const [pw, setPw] = useState(""); const [err, setErr] = useState(""); const [busy, setBusy] = useState(false);
  const [expired, setExpired] = useState(false);
  // Read the query string after mount: the 401 handler sets ?expired=1, and useSearchParams would need Suspense here.
  useEffect(() => { setExpired(new URLSearchParams(window.location.search).has("expired")); }, []);
  return (<Card className="mx-auto max-w-md">
    <h1 className="h1 mb-6">{t.auth.loginTitle}</h1>
    {expired && <div className="mb-4"><Notice>{t.errors.sessionExpired}</Notice></div>}
    <form className="space-y-4" onSubmit={async (e) => { e.preventDefault(); setBusy(true); setErr("");
      try { await login(email, pw);
        const next = new URLSearchParams(window.location.search).get("next");
        r.push(next && next.startsWith("/") && !next.startsWith("//") ? next : "/dashboard"); } catch (x: any) { setErr(x.message); } finally { setBusy(false); } }}>
      <div><label className="label" htmlFor="email">{t.auth.email}</label><input id="email" type="email" autoComplete="email" required className="input" value={email} onChange={(e) => setEmail(e.target.value)} /></div>
      <div><label className="label" htmlFor="pw">{t.auth.password}</label><input id="pw" type="password" autoComplete="current-password" required className="input" value={pw} onChange={(e) => setPw(e.target.value)} /></div>
      {err && <ErrorState message={err} />}
      <Button type="submit" disabled={busy} className="w-full">{busy ? t.common.loading : t.nav.login}</Button>
    </form>
    <p className="mt-4 text-sm text-ink-600">{t.auth.noAccount} <Link className="font-medium text-brand-700" href="/signup">{t.nav.signup}</Link></p>
  </Card>);
}
