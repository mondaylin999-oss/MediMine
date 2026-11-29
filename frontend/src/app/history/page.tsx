"use client";
import Link from "next/link";
import { useCallback, useEffect, useState } from "react";
import RequireAuth from "@/components/RequireAuth";
import { Badge, Button, Card, EmptyState, ErrorState, PageHeader, Reveal } from "@/components/ui";
import { ListSkeleton } from "@/components/skeleton";
import { api } from "@/lib/api";
import { useAuth } from "@/lib/auth";
import { useI18n } from "@/lib/i18n";

function Inner() {
  const { t, lang } = useI18n(); const { token } = useAuth();
  const [items, setItems] = useState<any[] | null>(null); const [err, setErr] = useState("");
  const load = useCallback(() => api<any[]>("/history", { token }).then(setItems).catch((e) => setErr(e.message)), [token]);
  useEffect(() => { load(); }, [load]);
  async function del(id?: string) {
    if (!confirm(id ? t.history.confirmDelete : t.history.confirmAll)) return;
    await api(id ? `/history/${id}` : "/history", { method: "DELETE", token }); load();
  }
  if (err) return <ErrorState message={err} onRetry={load} retryLabel={t.common.retry} />;
  if (!items) return <ListSkeleton label={t.common.loading} count={4} />;
  return (<>
    <PageHeader title={t.history.title}>{items.length > 0 && <Button variant="danger" onClick={() => del()}>{t.history.deleteAll}</Button>}</PageHeader>
    {items.length === 0 ? <EmptyState>{t.history.empty}</EmptyState> : (<div className="space-y-3">{items.map((a, i) => (<Reveal key={a.id} delay={Math.min(i, 8) * 45}><Card>
      <div className="flex flex-wrap items-center justify-between gap-2"><div>
        <p className="font-medium">{new Date(a.created_at).toLocaleString(lang === "my" ? "my-MM" : "en-GB")}</p>
        <p className="text-sm text-ink-600">{a.symptoms.filter((s: any) => s.present).map((s: any) => `${s.code.replace(/_/g, " ")}${s.severity ? ` (${(t.severity as any)[s.severity]})` : ""}`).join(", ")}</p>
        {a.top_match && <p className="text-sm">{t.results.possible}: {a.top_match}</p>}</div>
        <div className="flex items-center gap-2">{a.referral && <Badge tone={a.referral === "emergency" ? "danger" : "brand"}>{(t.referral as any)[a.referral]}</Badge>}
          <Link href={`/check/${a.id}/results`} className="text-sm font-medium text-brand-700">{t.history.open}</Link>
          <Button size="sm" variant="ghost" onClick={() => del(a.id)}>{t.common.delete}</Button></div></div></Card></Reveal>))}</div>)}
  </>);
}
export default function History() { return <RequireAuth><Inner /></RequireAuth>; }
