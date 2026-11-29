"use client";
import Link from "next/link";
import { useCallback, useEffect, useState } from "react";
import { Badge, Card, EmptyState, ErrorState, LinkButton, Notice, PageHeader, Reveal } from "@/components/ui";
import { CardGridSkeleton } from "@/components/skeleton";
import { api } from "@/lib/api";
import { useI18n } from "@/lib/i18n";

export default function Medicines() {
  const { t } = useI18n(); const [q, setQ] = useState(""); const [data, setData] = useState<any>(null); const [err, setErr] = useState("");
  const load = useCallback(() => { setErr(""); api(`/medicines?q=${encodeURIComponent(q)}`).then(setData).catch((e) => setErr(e.message)); }, [q]);
  useEffect(() => { const h = setTimeout(load, 250); return () => clearTimeout(h); }, [load]);
  return (<div className="space-y-6">
    <PageHeader title={t.meds.title} sub={t.meds.noDose}><LinkButton href="/medicines/interactions" variant="secondary">{t.meds.interactions}</LinkButton></PageHeader>
    <input className="input max-w-xl" type="search" aria-label={t.common.search} placeholder={t.meds.searchPh} value={q} onChange={(e) => setQ(e.target.value)} />
    {err && <ErrorState message={err} onRetry={load} retryLabel={t.common.retry} />}
    {err ? null : !data ? <CardGridSkeleton label={t.common.loading} /> : data.items.length === 0 ? <EmptyState>{data.message}</EmptyState> : (
      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">{data.items.map((m: any, i: number) => (
        <Reveal key={m.id} delay={Math.min(i, 8) * 40}><Link href={`/medicines/${m.id}`}><Card hover className="h-full">
          <div className="flex items-start justify-between gap-2"><h2 className="h2 capitalize">{m.generic_name}</h2>{m.review_status !== "approved" && <Badge tone="warn">{t.common.draftShort}</Badge>}</div>
          <p className="muted mt-1">{m.category}</p><p className="mt-3 text-sm">{t.meds.ingredients}: {m.ingredients.join(", ")}</p></Card></Link></Reveal>))}</div>)}
    <Notice tone="info">{t.disclaimer.short}</Notice>
  </div>);
}
