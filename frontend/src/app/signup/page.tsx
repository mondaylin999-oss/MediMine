"use client";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { useState } from "react";
import { Button, Card, ErrorState } from "@/components/ui";
import { useAuth } from "@/lib/auth";
import { useI18n } from "@/lib/i18n";

export default function Signup() {
  const { t, lang } = useI18n(); const { signup } = useAuth(); const r = useRouter();
  const [f, setF] = useState({ email: "", pw: "", name: "" }); const [err, setErr] = useState(""); const [busy, setBusy] = useState(false);
  return (<Card className="mx-auto max-w-md">
    <h1 className="h1 mb-2">{t.auth.signupTitle}</h1><p className="muted mb-6">{t.auth.signupNote}</p>
    <form className="space-y-4" onSubmit={async (e) => { e.preventDefault(); setBusy(true); setErr("");
      try { await signup(f.email, f.pw, f.name || undefined, lang); r.push("/settings"); } catch (x: any) { setErr(x.message); } finally { setBusy(false); } }}>
      <div><label className="label" htmlFor="name">{t.auth.name}</label><input id="name" className="input" value={f.name} onChange={(e) => setF({ ...f, name: e.target.value })} /></div>
      <div><label className="label" htmlFor="email">{t.auth.email}</label><input id="email" type="email" required autoComplete="email" className="input" value={f.email} onChange={(e) => setF({ ...f, email: e.target.value })} /></div>
      <div><label className="label" htmlFor="pw">{t.auth.password}</label><input id="pw" type="password" required minLength={10} autoComplete="new-password" className="input" value={f.pw} onChange={(e) => setF({ ...f, pw: e.target.value })} />
        <p className="muted mt-1">{t.auth.passwordHint}</p></div>
      {err && <ErrorState message={err} />}
      <Button type="submit" disabled={busy} className="w-full">{busy ? t.common.loading : t.nav.signup}</Button>
    </form>
    <p className="mt-4 text-sm text-ink-600">{t.auth.haveAccount} <Link className="font-medium text-brand-700" href="/login">{t.nav.login}</Link></p>
  </Card>);
}
