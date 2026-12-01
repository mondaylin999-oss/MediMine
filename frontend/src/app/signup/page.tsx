"use client";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { useState } from "react";
import AuthCard from "@/components/AuthCard";
import { Button, ErrorState } from "@/components/ui";
import { useAuth } from "@/lib/auth";
import { useI18n } from "@/lib/i18n";

export default function Signup() {
  const { t } = useI18n(); const { signup } = useAuth(); const r = useRouter();
  const [f, setF] = useState({ email: "", pw: "", name: "" }); const [err, setErr] = useState(""); const [busy, setBusy] = useState(false);
  return (<AuthCard title={t.auth.signupTitle} sub={t.auth.signupSub}
    footer={<>{t.auth.haveAccount} <Link className="font-medium text-brand-700 hover:text-brand-800" href="/login">{t.nav.login}</Link></>}>
    <form className="space-y-4" onSubmit={async (e) => { e.preventDefault(); setBusy(true); setErr("");
      try { await signup(f.email, f.pw, f.name || undefined); r.push("/settings"); } catch (x: any) { setErr(x.message); } finally { setBusy(false); } }}>
      <div><label className="label" htmlFor="name">{t.auth.name}</label><input id="name" className="input" value={f.name} onChange={(e) => setF({ ...f, name: e.target.value })} /></div>
      <div><label className="label" htmlFor="email">{t.auth.email}</label><input id="email" type="email" required autoComplete="email" className="input" value={f.email} onChange={(e) => setF({ ...f, email: e.target.value })} /></div>
      <div><label className="label" htmlFor="pw">{t.auth.password}</label><input id="pw" type="password" required minLength={10} autoComplete="new-password" className="input" value={f.pw} onChange={(e) => setF({ ...f, pw: e.target.value })} />
        <p className="muted mt-1">{t.auth.passwordHint}</p></div>
      {err && <ErrorState message={err} />}
      <Button type="submit" size="lg" disabled={busy} className="w-full">{busy ? t.common.loading : t.nav.signup}</Button>
    </form>
  </AuthCard>);
}
