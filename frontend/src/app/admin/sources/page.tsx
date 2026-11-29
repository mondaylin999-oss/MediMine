"use client";
import { useState } from "react";
import RequireAuth from "@/components/RequireAuth";
import SourceList from "@/components/SourceList";
import { Button, Card, ErrorState, PageHeader } from "@/components/ui";
import { api } from "@/lib/api";
import { useAuth } from "@/lib/auth";
import { useI18n } from "@/lib/i18n";

const FIELDS = ["organization", "title", "url", "licensing"] as const;
const TYPES = ["website", "api", "labeling", "guideline", "terminology"] as const;

function Inner() {
  const { t } = useI18n(); const { token, user } = useAuth();
  const [f, setF] = useState({ organization: "", title: "", url: "", source_type: "website", licensing: "", publication_date: "", last_updated_date: "" });
  const [msg, setMsg] = useState(""); const [err, setErr] = useState(""); const [k, setK] = useState(0);
  const label = (key: string) => (t.admin.fields as Record<string, string>)[key] ?? key;
  const typeLabel = (key: string) => (t.admin.sourceTypes as Record<string, string>)[key] ?? key;
  async function create(e: React.FormEvent) {
    e.preventDefault(); setErr(""); setMsg("");
    try {
      const data: any = { ...f, retrieval_date: new Date().toISOString().slice(0, 10) };
      for (const key of ["publication_date", "last_updated_date", "url", "licensing"]) if (!data[key]) data[key] = null;
      await api("/admin/entities/sources", { method: "POST", token, body: { data } }); setMsg(t.admin.sourceCreated); setK(k + 1);
    } catch (x: any) { setErr(x.message); }
  }
  return (<div className="space-y-6"><PageHeader title={t.admin.sources} sub={t.admin.sourcesSub} />
    {user?.role === "admin" && (<Card><form className="grid gap-3 sm:grid-cols-2" onSubmit={create}>
      {FIELDS.map((key) => (<div key={key}><label className="label" htmlFor={key}>{label(key)}</label>
        <input id={key} className="input" required={key === "organization" || key === "title"} value={f[key]} onChange={(e) => setF({ ...f, [key]: e.target.value })} /></div>))}
      <div><label className="label" htmlFor="type">{label("source_type")}</label><select id="type" className="input" value={f.source_type} onChange={(e) => setF({ ...f, source_type: e.target.value })}>
        {TYPES.map((x) => <option key={x} value={x}>{typeLabel(x)}</option>)}</select></div>
      <div><label className="label" htmlFor="pub">{label("publication_date")}</label><input id="pub" type="date" className="input" value={f.publication_date} onChange={(e) => setF({ ...f, publication_date: e.target.value })} /></div>
      <div className="sm:col-span-2 flex items-center gap-3"><Button type="submit">{t.admin.addSource}</Button>{msg && <span className="text-sm text-teal-700">{msg}</span>}</div>
      {err && <div className="sm:col-span-2"><ErrorState message={err} /></div>}</form></Card>)}
    <SourceList key={k} /></div>);
}
export default function AdminSources() { return <RequireAuth roles={["admin", "reviewer"]}><Inner /></RequireAuth>; }
