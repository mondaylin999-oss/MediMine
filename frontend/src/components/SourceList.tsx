"use client";
import { useCallback, useEffect, useState } from "react";
import { Badge, Card, ErrorState, PageHeader, Reveal } from "@/components/ui";
import { CardGridSkeleton } from "@/components/skeleton";
import { api } from "@/lib/api";
import { useI18n } from "@/lib/i18n";

export default function SourceList() {
  const { t } = useI18n(); const [s, setS] = useState<any[] | null>(null); const [err, setErr] = useState("");
  const load = useCallback(() => { setErr(""); api<any[]>("/sources").then(setS).catch((e) => setErr(e.message)); }, []);
  useEffect(() => { load(); }, [load]);
  if (err) return <ErrorState message={err} onRetry={load} retryLabel={t.common.retry} />;
  if (!s) return <CardGridSkeleton label={t.common.loading} count={4} />;
  return (<div className="grid gap-3 sm:grid-cols-2">{s.map((x, i) => (<Reveal key={x.id} delay={Math.min(i, 8) * 45}><Card>
    <div className="flex items-start justify-between gap-2"><div><p className="text-xs uppercase tracking-wide text-ink-500">{x.organization}</p>
      <h2 className="font-medium">{x.url ? <a className="text-brand-700 underline" href={x.url} target="_blank" rel="noreferrer">{x.title}</a> : x.title}</h2></div>
      <Badge tone={x.review_status === "approved" ? "teal" : "warn"}>{x.review_status}</Badge></div>
    <p className="mt-2 text-xs text-ink-500">{x.source_type} · retrieved {x.retrieval_date ?? "—"} · v{x.content_version}</p>
    {x.licensing && <p className="mt-2 text-xs text-ink-600">{x.licensing}</p>}</Card></Reveal>))}</div>);
}
