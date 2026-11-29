"use client";
import { useParams } from "next/navigation";
import { useCallback, useEffect, useState } from "react";
import { Badge, Card, ErrorState, PageHeader } from "@/components/ui";
import { DetailSkeleton } from "@/components/skeleton";
import { api } from "@/lib/api";
import { loc, useI18n } from "@/lib/i18n";

export default function ConditionPage() {
  const { code } = useParams<{ code: string }>(); const { t, lang } = useI18n();
  const [c, setC] = useState<any>(null); const [err, setErr] = useState("");
  const load = useCallback(() => { setErr(""); api(`/conditions/${code}`).then(setC).catch((e) => setErr(e.message)); }, [code]);
  useEffect(() => { load(); }, [load]);
  if (err) return <ErrorState message={err} onRetry={load} retryLabel={t.common.retry} />;
  if (!c) return <DetailSkeleton label={t.common.loading} />;
  return (<div className="mx-auto max-w-3xl space-y-4">
    <PageHeader title={loc(c, "name", lang)} sub={loc(c, "description", lang)} />
    {c.review_status !== "approved" && <Badge tone="warn">{t.common.draft}</Badge>}
    <Card><h2 className="h2 mb-3">{t.results.matching}</h2><ul className="flex flex-wrap gap-2">{c.symptoms.map((s: any) => (
      <li key={s.code}><Badge tone={s.is_key ? "brand" : "neutral"}>{lang === "my" ? s.name_my : s.name_en}</Badge></li>))}</ul></Card>
    <Card><h2 className="h2 mb-2">{t.results.nextSteps}</h2><p className="text-ink-700">{loc(c, "next_steps", lang)}</p>
      <p className="mt-2 text-sm">{t.referral[c.default_referral as keyof typeof t.referral]}</p></Card>
    <Card><h2 className="h2 mb-2">{t.results.references}</h2><ul className="text-sm">{c.references.map((r: any) => (
      <li key={r.id}>{r.url ? <a className="text-brand-700 underline" href={r.url} target="_blank" rel="noreferrer">{r.organization} — {r.title}</a> : `${r.organization} — ${r.title}`} <span className="text-ink-400">({(t.reviewStatus as Record<string, string>)[r.review_status] ?? r.review_status})</span></li>))}</ul></Card>
    <p className="muted">{t.disclaimer.short}</p>
  </div>);
}
