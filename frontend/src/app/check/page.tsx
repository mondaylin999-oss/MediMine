"use client";
import { useRouter } from "next/navigation";
import { useState } from "react";
import EmergencyPanel from "@/components/EmergencyPanel";
import SymptomEditor from "@/components/SymptomEditor";
import { Button, Card, ErrorState, Notice, PageHeader, Steps } from "@/components/ui";
import { api, assessmentTokens, type AssessmentState } from "@/lib/api";
import { useAuth } from "@/lib/auth";
import { useI18n } from "@/lib/i18n";

const EXAMPLES = ["I have a headache and mild fever.", "My stomach hurts after eating.", "I feel dizzy and tired.", "ခေါင်းကိုက်နေတယ်။", "အဖျားနည်းနည်းရှိပြီး လည်ချောင်းနာနေတယ်။"];

export default function Check() {
  const { t, lang } = useI18n(); const { token } = useAuth(); const r = useRouter();
  const [text, setText] = useState(""); const [consent, setConsent] = useState(false);
  const [state, setState] = useState<AssessmentState | null>(null); const [err, setErr] = useState(""); const [busy, setBusy] = useState(false);
  const [more, setMore] = useState("");

  async function start() {
    setBusy(true); setErr("");
    try {
      const s = await api<AssessmentState>("/assessments", { method: "POST", token, body: { text, language: lang, ai_processing_consent: consent } });
      assessmentTokens.set(s.id, s.access_token!); setState(s);
    } catch (e: any) { setErr(e.message); } finally { setBusy(false); }
  }
  async function update(body: object) {
    if (!state) return;
    setBusy(true); setErr("");
    try { setState(await api<AssessmentState>(`/assessments/${state.id}/symptoms`, { method: "POST", token, assessmentToken: assessmentTokens.get(state.id), body })); }
    catch (e: any) { setErr(e.message); } finally { setBusy(false); }
  }

  return (<div className="mx-auto max-w-3xl">
    <PageHeader title={t.check.title} sub={t.disclaimer.short} />
    <Steps steps={[t.check.step1, t.check.step2, t.check.step3, t.check.step4]} current={state ? 1 : 0} />
    {state?.safety.level === "emergency" && <div className="mb-6"><EmergencyPanel safety={state.safety} /></div>}
    {!state ? (<Card className="space-y-4">
      <label htmlFor="desc" className="h2 block">{t.check.describe}</label>
      <textarea id="desc" rows={5} maxLength={4000} className="input" placeholder={t.check.placeholder} value={text} onChange={(e) => setText(e.target.value)} />
      <div><p className="muted mb-2">{t.check.examples}</p><div className="flex flex-wrap gap-2">{EXAMPLES.map((x) => (
        <button key={x} onClick={() => setText(x)} className="rounded-full border border-ink-200 bg-white px-3 py-1 text-sm text-ink-700 hover:border-brand-300">{x}</button>))}</div></div>
      <label className="flex items-start gap-2 text-sm text-ink-600"><input type="checkbox" className="mt-1" checked={consent} onChange={(e) => setConsent(e.target.checked)} />{t.check.aiConsent}</label>
      {err && <ErrorState message={err} />}
      <Button size="lg" disabled={busy || text.trim().length < 2} onClick={start}>{busy ? t.common.loading : t.check.analyze}</Button>
    </Card>) : (<Card className="space-y-5">
      <div><h2 className="h2">{t.check.reviewTitle}</h2><p className="muted">{t.check.reviewSub}</p></div>
      {state.extraction?.llm_note && <Notice tone="info">{state.extraction.llm_note}</Notice>}
      {state.contradictions.length > 0 && <Notice>{t.check.contradictions} {state.contradictions.join(", ")}</Notice>}
      <SymptomEditor symptoms={state.symptoms} busy={busy} onCorrect={(c) => update({ corrections: [c] })} onRemove={(code) => update({ remove: [code] })} />
      <div className="space-y-2"><label className="label" htmlFor="more">{t.check.addMore}</label>
        <div className="flex gap-2"><input id="more" className="input" value={more} onChange={(e) => setMore(e.target.value)} />
          <Button variant="secondary" disabled={busy || !more.trim()} onClick={async () => { await update({ text: more }); setMore(""); }}>{t.meds.add}</Button></div></div>
      <div className="grid gap-4 sm:grid-cols-2">
        <div><label className="label" htmlFor="meds">{t.check.medicines}</label><input id="meds" className="input" defaultValue={state.current_medicines.join(", ")}
          onBlur={(e) => update({ current_medicines: e.target.value.split(",") })} /></div>
        <div><label className="label" htmlFor="alg">{t.check.allergies}</label><input id="alg" className="input" defaultValue={state.reported_allergies.join(", ")}
          onBlur={(e) => update({ reported_allergies: e.target.value.split(",") })} /></div>
      </div>
      {err && <ErrorState message={err} />}
      <div className="flex flex-wrap gap-3">
        {state.safety.level !== "emergency" && <Button size="lg" disabled={busy || state.symptoms.length === 0} onClick={() => r.push(`/check/${state.id}/questions`)}>{t.common.continue}</Button>}
        <Button variant="ghost" onClick={() => { setState(null); setText(""); }}>{t.results.newCheck}</Button>
      </div>
    </Card>)}
  </div>);
}
