"use client";
import { useCallback, useEffect, useState } from "react";
import RequireAuth from "@/components/RequireAuth";
import { Badge, Button, Card, EmptyState, ErrorState, PageHeader } from "@/components/ui";
import { ListSkeleton } from "@/components/skeleton";
import { api } from "@/lib/api";
import { useAuth } from "@/lib/auth";
import { useI18n } from "@/lib/i18n";

const STATUSES = ["draft", "in_review", "approved", "rejected"] as const;

function Inner() {
  const { t } = useI18n(); const { token } = useAuth();
  const [status, setStatus] = useState("draft"); const [q, setQ] = useState<any>(null); const [err, setErr] = useState("");
  const [open, setOpen] = useState<string | null>(null); const [hist, setHist] = useState<any[]>([]); const [comment, setComment] = useState("");
  const load = useCallback(() => api(`/admin/reviews?status=${status}`, { token }).then(setQ).catch((e) => setErr(e.message)), [status, token]);
  useEffect(() => { load(); }, [load]);
  const statusLabel = (s: string) => (t.reviewStatus as Record<string, string>)[s] ?? s;
  async function act(it: any, action: string) {
    setErr("");
    try { await api(`/admin/reviews/${it.entity}/${it.id}`, { method: "POST", token, body: { action, comment: comment || null } }); setComment(""); load(); }
    catch (e: any) { setErr(e.message); }
  }
  async function showHistory(it: any) { setOpen(it.id); setHist(await api(`/admin/reviews/history?entity=${it.entity}&entity_id=${it.id}`, { token })); }
  return (<div className="space-y-4"><PageHeader title={t.admin.queue} sub={t.admin.queueSub} />
    <div className="flex gap-2">{STATUSES.map((s) => (<Button key={s} size="sm" variant={s === status ? "primary" : "secondary"} onClick={() => setStatus(s)}>{statusLabel(s)}</Button>))}</div>
    {err && <ErrorState message={err} onRetry={load} retryLabel={t.common.retry} />}
    {!q ? <ListSkeleton label={t.common.loading} /> : q.items.length === 0 ? <EmptyState>{t.common.none}</EmptyState> : (<div className="space-y-2">{q.items.map((it: any) => (<Card key={`${it.entity}-${it.id}`} className="p-4">
      <div className="flex flex-wrap items-center justify-between gap-2"><div className="flex items-center gap-2"><Badge>{it.entity}</Badge><span className="font-medium">{it.label}</span>
        {it.version && <span className="text-xs text-ink-500">v{it.version}</span>}{it.is_demo && <Badge tone="warn">{t.common.demo}</Badge>}</div>
        <div className="flex flex-wrap gap-2">{status === "draft" && <Button size="sm" variant="secondary" onClick={() => act(it, "submit")}>{t.admin.submit}</Button>}
          {status !== "approved" && <Button size="sm" onClick={() => act(it, "approve")}>{t.admin.approve}</Button>}
          <Button size="sm" variant="ghost" onClick={() => act(it, "reject")}>{t.admin.reject}</Button>
          <Button size="sm" variant="ghost" onClick={() => showHistory(it)}>{t.admin.history}</Button></div></div>
      {open === it.id && (<div className="mt-3 space-y-2 text-xs"><input className="input" placeholder={t.admin.reviewComment} value={comment} onChange={(e) => setComment(e.target.value)} />
        <ul>{hist.map((h, i) => <li key={i}>{h.at.slice(0, 19)} — {h.action} (v{h.version}) {h.comment ?? ""}</li>)}</ul></div>)}
    </Card>))}</div>)}</div>);
}
export default function Reviews() { return <RequireAuth roles={["admin", "reviewer"]}><Inner /></RequireAuth>; }
