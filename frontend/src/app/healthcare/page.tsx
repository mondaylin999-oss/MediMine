"use client";
import { useSearchParams } from "next/navigation";
import { Suspense, useState } from "react";
import { Badge, Button, Card, EmptyState, ErrorState, Notice, PageHeader } from "@/components/ui";
import { ListSkeleton } from "@/components/skeleton";
import { api } from "@/lib/api";
import { useI18n } from "@/lib/i18n";

const CATS = ["hospital", "clinic", "pharmacy", "laboratory", "doctor", "specialist"] as const;

function Finder() {
  const { t } = useI18n(); const params = useSearchParams();
  const [cat, setCat] = useState<string>(params.get("category") ?? ""); const [place, setPlace] = useState("");
  const [data, setData] = useState<any>(null); const [err, setErr] = useState(""); const [busy, setBusy] = useState(false);
  const [origin, setOrigin] = useState<{ lat: number; lng: number } | null>(null);

  async function search(lat: number, lng: number) {
    setBusy(true); setErr(""); setOrigin({ lat, lng });
    try { setData(await api(`/healthcare/nearby?lat=${lat}&lng=${lng}&radius_km=5${cat ? `&category=${cat}` : ""}`)); }
    catch (e: any) { setErr(e.message); } finally { setBusy(false); }
  }
  function locate() {
    if (!navigator.geolocation) { setErr(t.finder.locDenied); return; }
    navigator.geolocation.getCurrentPosition((p) => search(p.coords.latitude, p.coords.longitude), () => setErr(t.finder.locDenied), { enableHighAccuracy: false, timeout: 10000 });
  }
  async function manual() {
    setBusy(true); setErr("");
    try { const g = await api<any>(`/healthcare/geocode?q=${encodeURIComponent(place)}`);
      if (g.results?.length) await search(g.results[0].lat, g.results[0].lng); else setErr(g.message ?? t.finder.notFound); }
    catch (e: any) { setErr(e.message); } finally { setBusy(false); }
  }
  const mapSrc = origin ? `https://www.openstreetmap.org/export/embed.html?bbox=${origin.lng - 0.03}%2C${origin.lat - 0.03}%2C${origin.lng + 0.03}%2C${origin.lat + 0.03}&layer=mapnik` : null;
  return (<div className="space-y-6">
    <PageHeader title={t.finder.title} sub={t.finder.privacy} />
    <Card className="space-y-4">
      <div className="flex flex-wrap gap-2" role="group" aria-label={t.finder.category}>
        {["", ...CATS].map((c) => (<Button key={c} size="sm" variant={cat === c ? "primary" : "secondary"} onClick={() => setCat(c)}>{c ? (t.finder as any)[c] : t.finder.all}</Button>))}</div>
      <div className="flex flex-wrap gap-2"><Button onClick={locate} disabled={busy}>{t.finder.useLocation}</Button>
        <form className="flex flex-1 gap-2" onSubmit={(e) => { e.preventDefault(); manual(); }}>
          <input className="input" aria-label={t.finder.manual} placeholder={t.finder.manual} value={place} onChange={(e) => setPlace(e.target.value)} />
          <Button type="submit" variant="secondary" disabled={busy || place.length < 2}>{t.common.search}</Button></form></div>
    </Card>
    {err && <ErrorState message={err} />}
    {busy && <ListSkeleton label={t.common.loading} count={2} />}
    {data && (<div className="grid gap-6 lg:grid-cols-2">
      <div className="space-y-3">
        {data.message && <Notice>{data.message}</Notice>}
        {data.results.length === 0 ? <EmptyState>{t.common.none}</EmptyState> : data.results.map((f: any, i: number) => (<Card key={i}>
          <div className="flex flex-wrap items-start justify-between gap-2"><div><h2 className="h2">{f.name}</h2><p className="muted">{(t.finder as any)[f.category]} · {f.distance_km} {t.finder.km}</p></div>
            <div className="flex gap-1">{f.is_emergency && <Badge tone="danger">{t.finder.emergencyDept}</Badge>}<Badge tone={f.verified ? "teal" : "neutral"}>{f.verified ? t.finder.verified : t.finder.unverified}</Badge></div></div>
          {f.address && <p className="mt-2 text-sm">{f.address}</p>}{f.opening_hours && <p className="text-sm text-ink-600">{f.opening_hours}</p>}
          <div className="mt-3 flex gap-3 text-sm"><a className="font-medium text-brand-700" href={f.directions_url} target="_blank" rel="noreferrer">{t.finder.directions}</a>
            {f.phone && <a className="font-medium text-brand-700" href={`tel:${f.phone}`}>{t.finder.call}</a>}</div>
          <p className="mt-2 text-xs text-ink-400">{f.data_source}</p></Card>))}
        <p className="muted">{data.notice}</p>
      </div>
      {mapSrc && <iframe title={t.finder.map} src={mapSrc} className="h-96 w-full rounded-xl2 border border-ink-100" loading="lazy" />}
    </div>)}
  </div>);
}
export default function Page() { return <Suspense><Finder /></Suspense>; }
