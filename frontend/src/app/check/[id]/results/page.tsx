"use client";
import Link from "next/link";
import { useParams } from "next/navigation";
import { useCallback, useEffect, useState } from "react";
import EmergencyPanel from "@/components/EmergencyPanel";
import { Badge, Button, Card, ErrorState, LinkButton, Notice, PageHeader, Reveal, Spinner, Steps } from "@/components/ui";
import { api, assessmentTokens, type Match, type MedicineSafety, type Result } from "@/lib/api";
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
    <div className="h-2 overflow-hidden rounded-full bg-ink-100" role="img" aria-label={`${t.results.scoreLabel} ${m.score} / 100`}><div className="h-full origin-left animate-growX rounded-full bg-gradient-to-r from-brand-500 to-teal-500" style={{ width: `${m.score}%` }} /></div>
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
      <p className="text-xs text-ink-600">{t.results.coverage} = {m.score_breakdown.coverage} · {t.results.explained} = {m.score_breakdown.explained} · {t.results.denialPenalty} = {m.score_breakdown.denial_penalty}</p></details>
    <div className="flex flex-wrap items-center gap-2 text-sm"><span className="font-medium">{t.results.references}:</span>
      {m.references.map((r) => r.url ? <a key={r.id} href={r.url} target="_blank" rel="noreferrer" className="text-brand-700 underline">{r.title}</a> : <span key={r.id}>{r.title}</span>)}
      {m.review_status !== "approved" && <Badge tone="warn">{t.common.draft}</Badge>}</div>
    <Link href={`/conditions/${m.condition_code}`} className="text-sm font-medium text-brand-700">{t.results.details} →</Link>
  </Card>);
}

function MedicineSafetyCard({ ms }: { ms: MedicineSafety }) {
  const { t } = useI18n();
  const any = ms.interactions.length || ms.allergy_conflicts.length || ms.duplicate_ingredients.length ||
    ms.unknown_medicines.length || ms.contraindications.length;
  return (<Card className="space-y-3">
    <div className="flex flex-wrap items-center justify-between gap-2"><h2 className="h2">{t.results.medicineSafety}</h2>
      {ms.uses_unreviewed_data && <Badge tone="warn">{t.common.draft}</Badge>}</div>
    {!any ? <p className="text-sm text-ink-600">{t.results.medicineSafetyNone}</p> : (<ul className="list-disc space-y-1 pl-5 text-sm">
      {ms.interactions.map((x, i) => (<li key={`i${i}`}><span className="font-medium capitalize">{x.severity}</span>: {x.medicines.join(" + ")} — {x.description}</li>))}
      {ms.allergy_conflicts.map((x, i) => (<li key={`a${i}`} className="text-warn-700"><span className="font-medium">{t.meds.allergyConflict}</span>: {x.medicine} ({x.ingredient})</li>))}
      {ms.duplicate_ingredients.map((x, i) => (<li key={`d${i}`}><span className="font-medium">{t.meds.duplicate}</span>: {x.ingredient} — {x.medicines.join(", ")}</li>))}
      {ms.unknown_medicines.length > 0 && <li>{t.meds.unknown}: {ms.unknown_medicines.join(", ")}</li>}
    </ul>)}
    <p className="text-xs text-ink-500">{ms.notice}</p>
    <Link href="/medicines/interactions" className="text-sm font-medium text-brand-700">{t.meds.interactions} →</Link>
  </Card>);
}

function Feedback({ id, token, at }: { id: string; token: string | null; at: string | null }) {
  const { t } = useI18n();
  const [state, setState] = useState<"idle" | "negative" | "sent">("idle");
  const [reason, setReason] = useState("wrong_match");
  const [comment, setComment] = useState("");
  const [busy, setBusy] = useState(false);
  const [err, setErr] = useState("");

  async function send(helpful: boolean) {
    setBusy(true); setErr("");
    try {
      await api(`/assessments/${id}/feedback`, { method: "POST", token, assessmentToken: at,
        body: { helpful, reason: helpful ? null : reason, comment: comment.trim() || null } });
      setState("sent");
    } catch (e: any) { setErr(e.message); } finally { setBusy(false); }
  }

  if (state === "sent") return <Notice tone="info">{t.results.feedbackThanks}</Notice>;
  const reasons: [string, string][] = [["wrong_match", t.results.reasonWrong], ["unsafe", t.results.reasonUnsafe],
    ["unclear", t.results.reasonUnclear], ["other", t.results.reasonOther]];
  return (<Card className="space-y-3">
    <p className="font-medium">{t.results.feedbackPrompt}</p>
    {state === "idle" ? (<div className="flex flex-wrap gap-2">
      <Button size="sm" variant="secondary" disabled={busy} onClick={() => send(true)}>{t.results.feedbackHelpful}</Button>
      <Button size="sm" variant="ghost" disabled={busy} onClick={() => setState("negative")}>{t.results.feedbackNotHelpful}</Button>
    </div>) : (<div className="space-y-3">
      <div className="flex flex-wrap gap-2">{reasons.map(([k, label]) => (
        <button key={k} type="button" onClick={() => setReason(k)}
          className={`rounded-full border px-3 py-1 text-sm ${reason === k ? "border-brand-500 bg-brand-50 text-brand-700" : "border-ink-200 text-ink-700"}`}>{label}</button>))}</div>
      <textarea className="input" rows={2} maxLength={1000} placeholder={t.results.feedbackComment}
        value={comment} onChange={(e) => setComment(e.target.value)} />
      {err && <ErrorState message={err} />}
      <div className="flex gap-2"><Button size="sm" disabled={busy} onClick={() => send(false)}>{t.results.feedbackSend}</Button>
        <Button size="sm" variant="ghost" onClick={() => setState("idle")}>{t.common.cancel}</Button></div>
    </div>)}
  </Card>);
}

export default function Results() {
  const { id } = useParams<{ id: string }>(); const { t } = useI18n(); const { token } = useAuth();
  const [res, setRes] = useState<Result | null>(null); const [err, setErr] = useState("");
  const at = assessmentTokens.get(id);
  const run = useCallback(async (force = false) => {
    setErr(""); setRes(null);
    try {
      let r: Result;
      try {
        r = await api<Result>(`/assessments/${id}/results`, { token, assessmentToken: at });
        if (r.stale || force) r = await api<Result>(`/assessments/${id}/analyze`, { method: "POST", token, assessmentToken: at });
      } catch (e: any) {
        // 404 means this assessment has not been analyzed yet; anything else is a real error.
        if (e?.status === 404) r = await api<Result>(`/assessments/${id}/analyze`, { method: "POST", token, assessmentToken: at });
        else throw e;
      }
      setRes(r);
    } catch (e: any) { setErr(e.message); }
  }, [id, token, at]);
  useEffect(() => { run(); }, [run]);

  async function download() {
    const txt = await api<string>(`/assessments/${id}/report?lang=both`, { token, assessmentToken: at, text: true });
    const url = URL.createObjectURL(new Blob([txt], { type: "text/markdown" }));
    const a = document.createElement("a"); a.href = url; a.download = `medimind-report-${id.slice(0, 8)}.md`; a.click(); URL.revokeObjectURL(url);
  }

  if (err) return <ErrorState message={err} onRetry={() => run(true)} retryLabel={t.common.retry} />;
  if (!res) return (<div className="mx-auto max-w-2xl"><Steps steps={[t.check.step1, t.check.step2, t.check.step3, t.check.step4]} current={3} />
    <Card className="py-12"><div className="flex justify-center"><Spinner label={t.check.analyzing} /></div></Card></div>);
  const cat = res.referral.category;
  const findCategory = cat === "pharmacist" ? "pharmacy" : cat === "urgent" ? "hospital" : cat === "doctor" ? "clinic" : null;
  return (<div className="mx-auto max-w-3xl space-y-6">
    <PageHeader title={t.results.title} sub={t.disclaimer.short}><div className="flex gap-2">
      <Button variant="secondary" onClick={download}>{t.results.download}</Button><LinkButton href="/check" variant="ghost">{t.results.newCheck}</LinkButton></div></PageHeader>
    {res.unreviewed_notice && <Notice>{res.unreviewed_notice}</Notice>}
    {res.outcome === "emergency" ? <EmergencyPanel safety={res.safety} contacts={res.emergency_contacts} /> : (<>
      <Card className={cat === "urgent" ? "border-warn-600 bg-warn-50" : ""}><p className="muted">{t.results.referral}</p>
        <p className="text-xl font-semibold">{(t.referral as any)[cat]}</p>
        {res.safety.triggers.map((x) => <p key={x.rule_code} className="mt-2 text-warn-700">{x.message_en}</p>)}</Card>
      {findCategory && <LinkButton href={`/healthcare?category=${findCategory}`} variant="secondary">{t.results.findCare}</LinkButton>}
      {res.outcome === "ranked" ? (<section className="space-y-4"><h2 className="h2">{t.results.possible}</h2>{res.matches.map((m, i) => (<Reveal key={m.condition_code} delay={Math.min(i, 6) * 60}><MatchCard m={m} /></Reveal>))}</section>)
        : (<Card className="space-y-3"><p className="text-lg font-medium">{t.results.insufficient}</p>
          {res.referral.contradictions?.length ? <p className="text-warn-700">{t.check.contradictions} {res.referral.contradictions.join(", ")}</p> : null}
          <LinkButton href={res.next_questions.length ? `/check/${id}/questions` : "/check"} variant="secondary">
            {res.next_questions.length ? t.results.resumeQuestions : t.results.addInfo}</LinkButton></Card>)}
    </>)}
    {res.medicine_safety && <MedicineSafetyCard ms={res.medicine_safety} />}
    <Feedback id={id} token={token} at={at} />
    <Card><h2 className="h2 mb-2">{t.results.limitations}</h2><ul className="list-disc space-y-1 pl-5 text-sm text-ink-600">{res.limitations.map((l) => <li key={l}>{l}</li>)}</ul>
      <p className="mt-3 text-xs text-ink-400">{Object.entries(res.engine_versions).map(([k, v]) => `${k}: ${v}`).join(" · ")}</p></Card>
  </div>);
}
