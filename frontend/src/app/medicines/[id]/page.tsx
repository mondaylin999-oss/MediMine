"use client";
import { useParams } from "next/navigation";
import { useCallback, useEffect, useState } from "react";
import { Badge, Card, ErrorState, Notice, PageHeader } from "@/components/ui";
import { DetailSkeleton } from "@/components/skeleton";
import { api } from "@/lib/api";
import { useI18n } from "@/lib/i18n";

export default function MedicineDetail() {
  const { id } = useParams<{ id: string }>(); const { t, lang } = useI18n(); const [m, setM] = useState<any>(null); const [err, setErr] = useState("");
  const load = useCallback(() => { setErr(""); api(`/medicines/${id}`).then(setM).catch((e) => setErr(e.message)); }, [id]);
  useEffect(() => { load(); }, [load]);
  if (err) return <ErrorState message={err} onRetry={load} retryLabel={t.common.retry} />;
  if (!m) return <DetailSkeleton label={t.common.loading} />;
  const cls: Record<string, string> = { otc: t.meds.otc, prescription: t.meds.prescription, varies: t.meds.varies, unknown: t.meds.unknownClass };
  const List = ({ title, items, tone }: { title: string; items: string[]; tone?: string }) => (<Card className={tone}><h2 className="h2 mb-2">{title}</h2>
    {items.length ? <ul className="list-disc space-y-1 pl-5 text-ink-700">{items.map((x) => <li key={x}>{x}</li>)}</ul> : <p className="muted">{t.common.none}</p>}</Card>);
  return (<div className="mx-auto max-w-3xl space-y-4">
    <PageHeader title={m.generic_name} sub={m.category}><div className="flex gap-2"><Badge tone="brand">{cls[m.classification]}</Badge>
      {m.review_status !== "approved" && <Badge tone="warn">{t.common.draft}</Badge>}</div></PageHeader>
    <Notice>{m.notice} {t.meds.noDose}</Notice>
    <Card><h2 className="h2 mb-2">{t.meds.uses}</h2><p>{(lang === "my" && m.general_uses_my) || m.general_uses_en}</p>
      <p className="mt-2 text-sm text-ink-500">{t.meds.ingredients}: {m.ingredients.join(", ")}{m.brand_names.length ? ` · ${m.brand_names.join(", ")}` : ""}</p></Card>
    <List title={t.meds.contraindications} items={m.contraindications} tone="border-danger-100" />
    <List title={t.meds.warnings} items={m.warnings} tone="border-warn-100" />
    <List title={t.meds.sideEffects} items={m.side_effects} />
    <Card><h2 className="h2 mb-2">{t.meds.age}</h2><p>{m.age_considerations}</p><h2 className="h2 mb-2 mt-4">{t.meds.pregnancy}</h2><p>{m.pregnancy_considerations}</p></Card>
    <Card><h2 className="h2 mb-2">{t.results.references}</h2><ul className="text-sm">{m.references.map((r: any) => <li key={r.id}>{r.organization} — {r.title} ({(t.reviewStatus as Record<string, string>)[r.review_status] ?? r.review_status})</li>)}</ul>
      <p className="mt-2 text-xs text-ink-500">{t.meds.lastReviewed}: {m.last_reviewed_at ?? "—"} · v{m.version}</p></Card>
  </div>);
}
