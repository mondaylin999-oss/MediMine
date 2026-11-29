"use client";
import { useParams, useRouter } from "next/navigation";
import { useCallback, useEffect, useState } from "react";
import EmergencyPanel from "@/components/EmergencyPanel";
import { Button, Card, ErrorState, PageHeader, Steps } from "@/components/ui";
import { ListSkeleton } from "@/components/skeleton";
import { api, assessmentTokens, type AssessmentState, type Question } from "@/lib/api";
import { useAuth } from "@/lib/auth";
import { useI18n } from "@/lib/i18n";

export default function Questions() {
  const { id } = useParams<{ id: string }>(); const { t, lang } = useI18n(); const { token } = useAuth(); const r = useRouter();
  const [state, setState] = useState<AssessmentState | null>(null); const [err, setErr] = useState(""); const [busy, setBusy] = useState(false);
  const [dur, setDur] = useState<Record<string, string>>({});
  const at = assessmentTokens.get(id);
  const load = useCallback(() => api<AssessmentState>(`/assessments/${id}`, { token, assessmentToken: at }).then(setState).catch((e) => setErr(e.message)), [id, token, at]);
  useEffect(() => { load(); }, [load]);
  useEffect(() => { if (state && state.next_questions.length === 0 && state.safety.level !== "emergency") r.replace(`/check/${id}/results`); }, [state, id, r]);

  async function answer(q: Question, value: unknown) {
    setBusy(true); setErr("");
    try { setState(await api(`/assessments/${id}/answers`, { method: "POST", token, assessmentToken: at, body: { answers: [{ question_key: q.key, value }] } })); }
    catch (e: any) { setErr(e.message); } finally { setBusy(false); }
  }
  async function skip(q: Question) {
    setBusy(true);
    try { setState(await api(`/assessments/${id}/skip-questions`, { method: "POST", token, assessmentToken: at, body: [q.key] })); } finally { setBusy(false); }
  }
  const label = (q: Question, o: string) => (q.key === "age_group" ? (t.age as any)[o] : (t.severity as any)[o] ?? (t.progression as any)[o] ?? o);

  if (err && !state) return <ErrorState message={err} onRetry={load} retryLabel={t.common.retry} />;
  if (!state) return <ListSkeleton label={t.common.loading} count={2} />;
  return (<div className="mx-auto max-w-2xl">
    <PageHeader title={t.check.questionsTitle} sub={t.check.questionsSub} />
    <Steps steps={[t.check.step1, t.check.step2, t.check.step3, t.check.step4]} current={2} />
    {state.safety.level === "emergency" ? <EmergencyPanel safety={state.safety} /> : (<div className="space-y-4">
      {state.next_questions.map((q) => (<Card key={q.key} className="space-y-3">
        <p className="font-medium">{lang === "my" ? q.text_my : q.text_en}</p>
        <div className="flex flex-wrap gap-2">
          {q.type === "yes_no" && (<><Button disabled={busy} variant="secondary" onClick={() => answer(q, true)}>{t.common.yes}</Button>
            <Button disabled={busy} variant="secondary" onClick={() => answer(q, false)}>{t.common.no}</Button></>)}
          {q.type === "choice" && q.options?.map((o) => <Button key={o} disabled={busy} variant="secondary" onClick={() => answer(q, o)}>{label(q, o)}</Button>)}
          {q.type === "duration" && (<form className="flex gap-2" onSubmit={(e) => { e.preventDefault(); if (dur[q.key]) answer(q, Number(dur[q.key])); }}>
            <input type="number" min={0} step="0.5" className="input w-32" aria-label={t.check.duration} placeholder={t.check.duration} value={dur[q.key] ?? ""} onChange={(e) => setDur({ ...dur, [q.key]: e.target.value })} />
            <Button disabled={busy} type="submit">{t.common.continue}</Button></form>)}
          <Button disabled={busy} variant="ghost" onClick={() => skip(q)}>{t.common.notSure}</Button>
        </div></Card>))}
      {err && <ErrorState message={err} />}
      <Button size="lg" onClick={() => r.push(`/check/${id}/results`)}>{t.check.seeResults}</Button>
    </div>)}
  </div>);
}
