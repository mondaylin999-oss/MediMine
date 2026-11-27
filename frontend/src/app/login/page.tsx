"use client";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { useState } from "react";
import { Button, Card, ErrorState } from "@/components/ui";
import { useAuth } from "@/lib/auth";
import { useI18n } from "@/lib/i18n";

export default function Login() {
  const { t } = useI18n(); const { login } = useAuth(); const r = useRouter();
  const [email, setEmail] = useState(""); const [pw, setPw] = useState(""); const [err, setErr] = useState(""); const [busy, setBusy] = useState(false);
  return (<Card className="mx-auto max-w-md">
    <h1 className="h1 mb-6">{t.auth.loginTitle}</h1>
    <form className="space-y-4" onSubmit={async (e) => { e.preventDefault(); setBusy(true); setErr("");
      try { await login(email, pw); r.push("/dashboard"); } catch (x: any) { setErr(x.message); } finally { setBusy(false); } }}>
      <div><label className="label" htmlFor="email">{t.auth.email}</label><input id="email" type="email" autoComplete="email" required className="input" value={email} onChange={(e) => setEmail(e.target.value)} /></div>
      <div><label className="label" htmlFor="pw">{t.auth.password}</label><input id="pw" type="password" autoComplete="current-password" required className="input" value={pw} onChange={(e) => setPw(e.target.value)} /></div>
      {err && <ErrorState message={err} />}
      <Button type="submit" disabled={busy} className="w-full">{busy ? t.common.loading : t.nav.login}</Button>
    </form>
    <p className="mt-4 text-sm text-ink-600">{t.auth.noAccount} <Link className="font-medium text-brand-700" href="/signup">{t.nav.signup}</Link></p>
  </Card>);
}
