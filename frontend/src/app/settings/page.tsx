"use client";
import { useRouter } from "next/navigation";
import { useCallback, useEffect, useState } from "react";
import RequireAuth from "@/components/RequireAuth";
import { Button, Card, PageHeader } from "@/components/ui";
import { FormSkeleton } from "@/components/skeleton";
import { api } from "@/lib/api";
import { useAuth } from "@/lib/auth";
import { type Lang, useI18n } from "@/lib/i18n";

function Inner() {
  const { t, setLang } = useI18n(); const { token, logout } = useAuth(); const r = useRouter();
  const [p, setP] = useState<any>(null); const [allergies, setAllergies] = useState<any[]>([]); const [newA, setNewA] = useState("");
  const load = useCallback(async () => { setP(await api("/me/profile", { token })); setAllergies(await api("/me/allergies", { token })); }, [token]);
  useEffect(() => { load(); }, [load]);
  const save = async (body: object) => setP(await api("/me/profile", { method: "PUT", token, body }));
  const consent = async (consent_type: string, granted: boolean) => { await api("/me/consents", { method: "POST", token, body: { consent_type, granted } }); load(); };
  async function exportData() {
    const d = await api("/me/export", { token });
    const url = URL.createObjectURL(new Blob([JSON.stringify(d, null, 2)], { type: "application/json" }));
    const a = document.createElement("a"); a.href = url; a.download = "medimind-my-data.json"; a.click(); URL.revokeObjectURL(url);
  }
  async function deleteAccount() { if (!confirm(t.settings.confirmDeleteAccount)) return; await api("/me", { method: "DELETE", token }); logout(); r.push("/"); }
  if (!p) return <FormSkeleton label={t.common.loading} />;
  return (<div className="mx-auto max-w-2xl space-y-4">
    <PageHeader title={t.settings.title} />
    <Card className="grid gap-4 sm:grid-cols-2">
      <div><label className="label" htmlFor="lang">{t.settings.language}</label><select id="lang" className="input" value={p.preferred_language}
        onChange={(e) => { save({ preferred_language: e.target.value }); setLang(e.target.value as Lang); }}><option value="en">{t.settings.languageEnglish}</option><option value="my">{t.settings.languageBurmese}</option></select></div>
      <div><label className="label" htmlFor="age">{t.settings.ageGroup}</label><select id="age" className="input" value={p.age_group ?? ""} onChange={(e) => save({ age_group: e.target.value || null })}>
        <option value="">—</option>{Object.entries(t.age).map(([k, v]) => <option key={k} value={k}>{v}</option>)}</select></div>
    </Card>
    <Card className="space-y-4">
      <label className="flex items-start gap-3"><input type="checkbox" className="mt-1" checked={p.store_history} onChange={(e) => save({ store_history: e.target.checked })} />
        <span><span className="font-medium">{t.settings.storeHistory}</span><span className="block text-sm text-ink-500">{t.settings.storeHistoryHint}</span></span></label>
      <label className="flex items-start gap-3"><input type="checkbox" className="mt-1" checked={!!p.consents.ai_processing?.granted} onChange={(e) => consent("ai_processing", e.target.checked)} />
        <span className="font-medium">{t.settings.aiConsent}</span></label>
      <p className="text-xs text-ink-400">{t.settings.policy} {p.policy_version}</p>
    </Card>
    <Card><h2 className="h2 mb-3">{t.settings.allergies}</h2>
      <ul className="mb-3 flex flex-wrap gap-2">{allergies.map((a) => (<li key={a.id}><button className="rounded-full bg-danger-50 px-3 py-1 text-sm text-danger-700"
        onClick={async () => { await api(`/me/allergies/${a.id}`, { method: "DELETE", token }); load(); }}>{a.substance} ×</button></li>))}</ul>
      <form className="flex gap-2" onSubmit={async (e) => { e.preventDefault(); if (!newA.trim()) return; await api("/me/allergies", { method: "POST", token, body: { substance: newA } }); setNewA(""); load(); }}>
        <input className="input" aria-label={t.settings.addAllergy} placeholder={t.settings.addAllergy} value={newA} onChange={(e) => setNewA(e.target.value)} /><Button type="submit" variant="secondary">{t.meds.add}</Button></form></Card>
    <Card className="flex flex-wrap gap-3"><Button variant="secondary" onClick={exportData}>{t.settings.export}</Button><Button variant="danger" onClick={deleteAccount}>{t.settings.deleteAccount}</Button></Card>
  </div>);
}
export default function Settings() { return <RequireAuth><Inner /></RequireAuth>; }
