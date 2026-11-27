"use client";
import { useState } from "react";
import { Badge, Button, Card, ErrorState, Notice, PageHeader } from "@/components/ui";
import { api } from "@/lib/api";
import { useAuth } from "@/lib/auth";
import { useI18n } from "@/lib/i18n";

export default function Interactions() {
  const { t } = useI18n(); const { token, user } = useAuth();
  const [meds, setMeds] = useState<string[]>([]); const [input, setInput] = useState(""); const [allergies, setAllergies] = useState("");
  const [res, setRes] = useState<any>(null); const [err, setErr] = useState(""); const [busy, setBusy] = useState(false);
  const add = () => { const v = input.trim(); if (v && !meds.includes(v)) setMeds([...meds, v]); setInput(""); };
  async function check() {
    setBusy(true); setErr("");
    try { setRes(await api("/medicines/interactions", { method: "POST", token, body: { medicine_names: meds, allergies: allergies.split(",").map((x) => x.trim()).filter(Boolean), include_saved_allergies: !!user } })); }
    catch (e: any) { setErr(e.message); } finally { setBusy(false); }
  }
  return (<div className="mx-auto max-w-3xl space-y-4">
    <PageHeader title={t.meds.interactions} sub={t.meds.interactionsSub} />
    <Card className="space-y-4">
      <form className="flex gap-2" onSubmit={(e) => { e.preventDefault(); add(); }}>
        <input className="input" aria-label={t.meds.searchPh} placeholder={t.meds.searchPh} value={input} onChange={(e) => setInput(e.target.value)} /><Button type="submit" variant="secondary">{t.meds.add}</Button></form>
      <ul className="flex flex-wrap gap-2">{meds.map((m) => (<li key={m}><button onClick={() => setMeds(meds.filter((x) => x !== m))} className="rounded-full bg-brand-50 px-3 py-1 text-sm text-brand-700">{m} ×</button></li>))}</ul>
      <div><label className="label" htmlFor="alg">{t.check.allergies}</label><input id="alg" className="input" value={allergies} onChange={(e) => setAllergies(e.target.value)} /></div>
      {err && <ErrorState message={err} />}
      <Button disabled={busy || meds.length === 0} onClick={check}>{busy ? t.common.loading : t.meds.check}</Button>
    </Card>
    {res && (<div className="space-y-4">
      {res.allergy_conflicts.map((a: any) => <Card key={a.medicine_id} className="border-danger-600 bg-danger-50"><p className="font-semibold text-danger-800">{t.meds.allergyConflict}: {a.medicine} ({a.ingredient})</p></Card>)}
      {res.interactions.length ? res.interactions.map((i: any, n: number) => (<Card key={n}><div className="flex items-center gap-2"><Badge tone={i.severity === "major" ? "danger" : "warn"}>{i.severity}</Badge>
        <span className="font-medium capitalize">{i.medicines.join(" + ")}</span></div><p className="mt-2 text-ink-700">{i.description}</p></Card>))
        : <Card><p className="font-medium">{t.meds.noInteractions}</p><p className="text-warn-700">{t.meds.notSafe}</p></Card>}
      {res.duplicate_ingredients.map((d: any) => <Notice key={d.ingredient}>{t.meds.duplicate}: {d.ingredient} ({d.medicines.join(", ")})</Notice>)}
      {res.unknown_medicines.length > 0 && <Notice>{t.meds.unknown}: {res.unknown_medicines.join(", ")}</Notice>}
      {res.uses_unreviewed_data && <Notice>{t.common.draft}</Notice>}
      <p className="muted">{res.notice}</p>
    </div>)}
  </div>);
}
