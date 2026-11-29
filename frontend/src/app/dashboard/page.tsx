"use client";
import Link from "next/link";
import { useCallback, useEffect, useState } from "react";
import RequireAuth from "@/components/RequireAuth";
import { Badge, Card, EmptyState, ErrorState, LinkButton, PageHeader } from "@/components/ui";
import { SkeletonRows } from "@/components/skeleton";
import { api } from "@/lib/api";
import { useAuth } from "@/lib/auth";
import { useI18n } from "@/lib/i18n";

function Inner() {
  const { t } = useI18n(); const { user, token } = useAuth();
  const [items, setItems] = useState<any[]>([]); const [loaded, setLoaded] = useState(false); const [err, setErr] = useState("");
  // A failed load must not look like "you have no history".
  const load = useCallback(() => {
    setErr(""); setLoaded(false);
    api<any[]>("/history?limit=5", { token }).then(setItems)
      .catch((e) => { setItems([]); setErr(e.message); }).finally(() => setLoaded(true));
  }, [token]);
  useEffect(() => { load(); }, [load]);
  return (<>
    <PageHeader title={`${t.dashboard.welcome}${user?.display_name ? `, ${user.display_name}` : ""}`} sub={t.brand.tagline} />
    <div className="grid gap-6 lg:grid-cols-3">
      <Card className="lg:col-span-2"><h2 className="h2 mb-4">{t.dashboard.recent}</h2>
        {err ? <ErrorState message={err} onRetry={load} retryLabel={t.common.retry} /> : !loaded ? <SkeletonRows rows={3} /> : items.length === 0 ? <EmptyState>{t.history.empty}</EmptyState> : (<ul className="divide-y divide-ink-100">{items.map((a) => (
          <li key={a.id} className="flex items-center justify-between py-3 text-sm"><span>{new Date(a.created_at).toLocaleDateString()} · {a.top_match ?? (t.outcome as Record<string, string>)[a.outcome] ?? a.outcome ?? "—"}</span>
            {a.referral && <Badge tone={a.referral === "emergency" ? "danger" : "brand"}>{(t.referral as any)[a.referral]}</Badge>}</li>))}</ul>)}
        <Link href="/history" className="mt-4 inline-block text-sm font-medium text-brand-700">{t.nav.history} →</Link></Card>
      <Card><h2 className="h2 mb-4">{t.dashboard.quick}</h2><div className="flex flex-col gap-2">
        <LinkButton href="/check">{t.nav.check}</LinkButton><LinkButton href="/medicines" variant="secondary">{t.nav.medicines}</LinkButton>
        <LinkButton href="/healthcare" variant="secondary">{t.nav.finder}</LinkButton><LinkButton href="/settings" variant="ghost">{t.nav.settings}</LinkButton></div></Card>
    </div></>);
}
export default function Dashboard() { return <RequireAuth><Inner /></RequireAuth>; }
