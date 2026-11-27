"use client";
import Link from "next/link";
import { useParams } from "next/navigation";
import { useCallback, useEffect, useState } from "react";
import EmergencyPanel from "@/components/EmergencyPanel";
import { Badge, Button, Card, ErrorState, LinkButton, Notice, PageHeader, Spinner, Steps } from "@/components/ui";
import { api, assessmentTokens, type Match, type Result } from "@/lib/api";
import { useAuth } from "@/lib/auth";
import { loc, useI18n } from "@/lib/i18n";

function MatchCard({ m }: { m: Match }) {
  const { t, lang } = useI18n();
  const names = (xs: { name_en: string; name_my: string }[]) => xs.map((x) => (lang === "my" ? x.name_my : x.name_en)).join(", ") || "—";
  return (<Card className="space-y-4">
    <div className="flex flex-wrap items-start justify-between gap-3">
      <div><h3 className="text-lg font-semibold">{loc(m, "name", lang)}</h3><p className="mt-1 text-ink-600">{loc(m, "description", lang)}</p></div>
      <div className="min-w-[160px] text-right"><p className="text-2xl font-semibold text-brand-700">{m.score}<span className="text-base text-ink-400">/100</span></p>
        <p className="text-xs text-ink-500">{t.results.scoreLabel}</p></div>
    </div>
    <div className="h-2 rounded-full bg-ink-100" role="img" aria-label={`${t.results.scoreLabel} ${m.score} / 100`}><div className="h-2 rounded-full bg-brand-500" style={{ width: `${m.score}%` }} /></div>
    <p className="text-xs text-ink-500">{t.results.scoreNote}</p>
    <dl className="grid gap-3 text-sm sm:grid-cols-2">
      <div><dt className="font-medium text-teal-700">{t.results.matching}</dt><dd>{names(m.matching_symptoms)}</dd></div>
      <div><dt className="font-medium text-ink-700">{t.results.notMatching}</dt><dd>{names(m.unexplained_symptoms)}</dd></div>
      <div><dt className="font-medium text-warn-700">{t.results.missing}</dt><dd>{names(m.missing_key_symptoms.concat(m.missing_other_symptoms).slice(0, 6))}</dd></div>
      <div><dt className="font-medium text-ink-700">{t.results.denied}</dt><dd>{names(m.denied_symptoms)}</dd></div>
      <div><dt className="font-medium text-ink-700">{t.results.others}</dt><dd>{m.other_possible_explanations.join(", ") || "—"}</dd></div>
      <div><dt className="font-medium text-ink-700">{t.results.nextSteps}</dt><dd>{loc(m, "next_steps", lang)}</dd></div>
    </dl>
    <p className="text-sm"><span className="font-medium">{t.results.why}</span> {m.why_professional}</p>
    <details className="text-sm"><summary className="cursor-pointer font-medium text-brand-700">{t.results.howScored}</summary>
      <p className="mt-2 font-mono text-xs">{m.score_breakdown.formula}</p>
      <p className="text-xs text-ink-600">coverage = {m.score_breakdown.coverage} · explained = {m.score_breakdown.explained} · denial_penalty = {m.score_breakdown.denial_penalty}</p></details>
    <div className="flex flex-wrap items-center gap-2 text-sm"><span className="font-medium">{t.results.references}:</span>
      {m.references.map((r) => r.url ? <a key={r.id} href={r.url} target="_blank" rel="noreferrer" className="text-brand-700 underline">{r.title}</a> : <span key={r.id}>{r.title}</span>)}
      {m.review_status !== "approved" && <Badge tone="warn">{t.common.draft}</Badge>}</div>
    <Link href={`/conditions/${m.condition_code}`} className="text-sm font-medium text-brand-700">{t.results.details} →</Link>
  </Card>);
}

export default function Results() {
  const { id } = useParams<{ id: string }>(); const { t } = useI18n(); const { token } = useAuth();
  const [res, setRes] = useState<Result | null>(null); const [err, setErr] = useState("");
  const at = assessmentTokens.get(id);
  const run = useCallback(() => { setErr(""); setRes(null);
    api<Result>(`/assessments/${id}/analyze`, { method: "POST", token, assessmentToken: at }).then(setRes).catch((e) => setErr(e.message)); }, [id, token, at]);
  useEffect(() => { run(); }, [run]);

  async function download() {
    const txt = await api<string>(`/assessments/${id}/report?lang=both`, { token, assessmentToken: at, text: true });
    const url = URL.createObjectURL(new Blob([txt], { type: "text/markdown" }));
    const a = document.createElement("a"); a.href = url; a.download = `medimind-report-${id.slice(0, 8)}.md`; a.click(); URL.revokeObjectURL(url);
  }

  if (err) return <ErrorState message={err} onRetry={run} retryLabel={t.common.retry} />;
  if (!res) return (<div className="mx-auto max-w-2xl"><Steps steps={[t.check.step1, t.check.step2, t.check.step3, t.check.step4]} current={3} />
    <Card className="py-12"><div className="flex justify-center"><Spinner label={t.check.analyzing} /></div></Card></div>);
  const cat = res.referral.category;
  return (<div className="mx-auto max-w-3xl space-y-6">
    <PageHeader title={t.results.title} sub={t.disclaimer.short}><div className="flex gap-2">
      <Button variant="secondary" onClick={download}>{t.results.download}</Button><LinkButton href="/check" variant="ghost">{t.results.newCheck}</LinkButton></div></PageHeader>
    {res.unreviewed_notice && <Notice>{res.unreviewed_notice}</Notice>}
    {res.outcome === "emergency" ? <EmergencyPanel safety={res.safety} contacts={res.emergency_contacts} /> : (<>
      <Card className={cat === "urgent" ? "border-warn-600 bg-warn-50" : ""}><p className="muted">{t.results.referral}</p>
        <p className="text-xl font-semibold">{(t.referral as any)[cat]}</p>
        {res.safety.triggers.map((x) => <p key={x.rule_code} className="mt-2 text-warn-700">{x.message_en}</p>)}</Card>
      {res.outcome === "ranked" ? (<section className="space-y-4"><h2 className="h2">{t.results.possible}</h2>{res.matches.map((m) => <MatchCard key={m.condition_code} m={m} />)}</section>)
        : (<Card className="space-y-3"><p className="text-lg font-medium">{t.results.insufficient}</p>
          {res.referral.contradictions?.length ? <p className="text-warn-700">{t.check.contradictions} {res.referral.contradictions.join(", ")}</p> : null}
          <LinkButton href="/check" variant="secondary">{t.results.addInfo}</LinkButton></Card>)}
    </>)}
    <Card><h2 className="h2 mb-2">{t.results.limitations}</h2><ul className="list-disc space-y-1 pl-5 text-sm text-ink-600">{res.limitations.map((l) => <li key={l}>{l}</li>)}</ul>
      <p className="mt-3 text-xs text-ink-400">{Object.entries(res.engine_versions).map(([k, v]) => `${k}: ${v}`).join(" · ")}</p></Card>
  </div>);
}
