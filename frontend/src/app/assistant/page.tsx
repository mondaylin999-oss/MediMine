"use client";
import { useState } from "react";
import EmergencyPanel from "@/components/EmergencyPanel";
import { Badge, Button, Card, ErrorState, Notice, PageHeader, Spinner } from "@/components/ui";
import { api } from "@/lib/api";
import { useI18n } from "@/lib/i18n";

type Turn = { q: string; a: any };

export default function Assistant() {
  const { t, lang } = useI18n(); const [q, setQ] = useState(""); const [turns, setTurns] = useState<Turn[]>([]); const [busy, setBusy] = useState(false); const [err, setErr] = useState("");
  async function ask() {
    const question = q.trim(); if (!question) return; setBusy(true); setErr("");
    try { const a = await api("/assistant/ask", { method: "POST", body: { question, language: lang } }); setTurns([...turns, { q: question, a }]); setQ(""); }
    catch (e: any) { setErr(e.message); } finally { setBusy(false); }
  }
  return (<div className="mx-auto max-w-3xl space-y-4">
    <PageHeader title={t.assistant.title} sub={t.assistant.sub} />
    {turns.map((turn, i) => (<div key={i} className="space-y-2">
      <div className="ml-auto max-w-[85%] rounded-xl2 bg-brand-600 px-4 py-3 text-white">{turn.q}</div>
      {turn.a.type === "emergency" ? <EmergencyPanel safety={turn.a.safety} contacts={turn.a.emergency_contacts} /> : (<Card className="max-w-[95%] space-y-3">
        <p className="whitespace-pre-line text-ink-800">{turn.a.answer}</p>
        {turn.a.mode === "extractive" && <p className="text-xs text-ink-500">{t.assistant.extractive}</p>}
        {turn.a.citations?.length > 0 && (<ol className="space-y-1 border-t border-ink-100 pt-2 text-xs text-ink-600">{turn.a.citations.map((c: any) => (
          <li key={c.n}>[{c.n}] {c.title} — {c.source.url ? <a className="underline" href={c.source.url} target="_blank" rel="noreferrer">{c.source.title}</a> : c.source.title} {c.review_status !== "approved" && <Badge tone="warn">{t.common.draft}</Badge>}</li>))}</ol>)}
      </Card>)}</div>))}
    {busy && <Spinner label={t.common.loading} />}
    {err && <ErrorState message={err} />}
    <form className="flex gap-2" onSubmit={(e) => { e.preventDefault(); ask(); }}>
      <input className="input" aria-label={t.assistant.ph} placeholder={t.assistant.ph} value={q} maxLength={1000} onChange={(e) => setQ(e.target.value)} />
      <Button type="submit" disabled={busy || q.trim().length < 2}>{t.assistant.ask}</Button></form>
    <Notice tone="info">{t.disclaimer.short}</Notice>
  </div>);
}
