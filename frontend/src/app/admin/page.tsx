"use client";
import Link from "next/link";
import { useEffect, useState } from "react";
import RequireAuth from "@/components/RequireAuth";
import { Badge, Button, Card, ErrorState, PageHeader } from "@/components/ui";
import { TableSkeleton } from "@/components/skeleton";
import { api } from "@/lib/api";
import { useAuth } from "@/lib/auth";
import { useI18n } from "@/lib/i18n";

const lookup = (d: Record<string, string>, key: string | null | undefined) => (key && d[key]) || key || "—";

function Inner() {
  const { t } = useI18n(); const { token, user } = useAuth();
  const [rules, setRules] = useState<any[] | null>(null); const [ev, setEv] = useState<any>(null); const [logs, setLogs] = useState<any[]>([]);
  const [users, setUsers] = useState<any[]>([]); const [feedback, setFeedback] = useState<any[]>([]);
  const [err, setErr] = useState(""); const [busy, setBusy] = useState(false); const [reload, setReload] = useState(0);
  const status = (s: string | null | undefined) => lookup(t.reviewStatus as Record<string, string>, s);
  const level = (l: string | null | undefined) => lookup(t.admin.levels as Record<string, string>, l);
  const role = (r: string | null | undefined) => lookup(t.admin.roles as Record<string, string>, r);
  const reasons: Record<string, string> = { wrong_match: t.results.reasonWrong, unsafe: t.results.reasonUnsafe, unclear: t.results.reasonUnclear, other: t.results.reasonOther };
  const reasonLabel = (r: string) => reasons[r] ?? r;
  useEffect(() => {
    api<any[]>("/admin/safety-rules", { token }).then(setRules).catch((e) => setErr(e.message));
    api<any[]>("/admin/feedback?limit=20", { token }).then(setFeedback).catch((e) => setErr((p) => p || e.message));
    if (user?.role === "admin") { api<any[]>("/admin/audit-logs?limit=20", { token }).then(setLogs).catch((e) => setErr((p) => p || e.message)); api<any[]>("/admin/users", { token }).then(setUsers).catch((e) => setErr((p) => p || e.message)); }
  }, [token, user, reload]);
  async function runEval() { setBusy(true); try { setEv(await api("/admin/evaluations/safety", { method: "POST", token })); } catch (e: any) { setErr(e.message); } finally { setBusy(false); } }
  async function setRole(id: string, role: string) { await api(`/admin/users/${id}/role`, { method: "PUT", token, body: { role } }); setUsers(await api("/admin/users", { token })); }
  return (<div className="space-y-6">
    <PageHeader title={t.admin.title}><div className="flex gap-2"><Link className="font-medium text-brand-700" href="/admin/reviews">{t.admin.reviews}</Link>
      <span className="text-ink-300">·</span><Link className="font-medium text-brand-700" href="/admin/sources">{t.admin.sources}</Link></div></PageHeader>
    {err && <ErrorState message={err} onRetry={() => { setErr(""); setRules(null); setReload((n) => n + 1); }} retryLabel={t.common.retry} />}
    <Card><div className="mb-3 flex items-center justify-between"><h2 className="h2">{t.admin.eval}</h2><Button onClick={runEval} disabled={busy}>{t.admin.runEval}</Button></div>
      {ev && (<div className="space-y-2 text-sm"><p>{ev.passed}/{ev.total} {t.admin.passed} · <span className={ev.dangerous_false_negatives ? "font-bold text-danger-700" : "text-teal-700"}>{t.admin.fn}: {ev.dangerous_false_negatives}</span> · {t.admin.falsePositives}: {ev.false_positive_emergencies}</p>
        <p className="text-warn-700">{ev.note}</p>
        <ul className="max-h-64 overflow-auto rounded border border-ink-100">{ev.results.map((r: any) => (<li key={r.id} className="flex justify-between border-b border-ink-50 px-3 py-1">
          <span>{r.id}</span><span className={r.pass ? "text-teal-700" : "text-danger-700"}>{r.expected} → {r.actual}</span></li>))}</ul></div>)}</Card>
    <Card><h2 className="h2 mb-3">{t.admin.rules}</h2>{!rules ? (err ? null : <TableSkeleton label={t.common.loading} />) : (<table className="w-full text-left text-sm"><thead className="text-ink-500"><tr><th className="py-2">{t.admin.colCode}</th><th>{t.admin.colLevel}</th><th>{t.admin.colVersion}</th><th>{t.admin.colStatus}</th></tr></thead>
      <tbody>{rules.map((r) => { const v = r.versions.find((x: any) => x.version === r.current_version); return (<tr key={r.id} className="border-t border-ink-100">
        <td className="py-2 font-mono text-xs">{r.code}</td><td><Badge tone={r.level === "emergency" ? "danger" : "warn"}>{level(r.level)}</Badge></td><td>v{r.current_version}</td>
        <td><Badge tone={v?.review_status === "approved" ? "teal" : "warn"}>{status(v?.review_status)}</Badge></td></tr>); })}</tbody></table>)}</Card>
    <Card><h2 className="h2 mb-3">{t.admin.feedbackTitle}</h2>
      {feedback.length === 0 ? <p className="text-sm text-ink-600">{t.admin.feedbackEmpty}</p> : (
        <ul className="divide-y divide-ink-100 text-sm">{feedback.map((f) => (<li key={f.id} className="py-2">
          <div className="flex flex-wrap items-center gap-2">
            <Badge tone={f.helpful ? "teal" : "warn"}>{f.helpful ? t.admin.helpful : t.admin.notHelpful}</Badge>
            {f.reason && <span className="text-xs text-ink-500">{reasonLabel(f.reason)}</span>}
            {f.outcome && <span className="text-xs text-ink-400">{lookup(t.outcome as Record<string, string>, f.outcome)}</span>}
            <span className="text-xs text-ink-400">{f.at.slice(0, 19)}</span>
          </div>
          {f.comment && <p className="mt-1 text-ink-700">{f.comment}</p>}
        </li>))}</ul>)}
    </Card>
    {user?.role === "admin" && (<>
      <Card><h2 className="h2 mb-3">{t.admin.users}</h2><ul className="divide-y divide-ink-100 text-sm">{users.map((u) => (<li key={u.id} className="flex items-center justify-between py-2">
        <span>{u.email}</span><select aria-label={t.admin.roleLabel} className="input w-36" value={u.role} onChange={(e) => setRole(u.id, e.target.value)}>
          {(["user", "reviewer", "admin"] as const).map((r) => <option key={r} value={r}>{role(r)}</option>)}</select></li>))}</ul></Card>
      <Card><h2 className="h2 mb-3">{t.admin.audit}</h2><ul className="space-y-1 font-mono text-xs">{logs.map((l) => (<li key={l.id}>{l.at.slice(0, 19)} {l.action} {l.entity_type ?? ""} {JSON.stringify(l.details)}</li>))}</ul></Card>
    </>)}
  </div>);
}
export default function Admin() { return <RequireAuth roles={["admin", "reviewer"]}><Inner /></RequireAuth>; }
