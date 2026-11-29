"use client";
import type { Symptom } from "@/lib/api";
import { useI18n } from "@/lib/i18n";
import { Badge, Button, EmptyState } from "./ui";

type Correction = { code: string; present: boolean; severity: string | null; duration_days: number | null; progression: string | null; onset: string | null };

export default function SymptomEditor({ symptoms, onCorrect, onRemove, busy }: { symptoms: Symptom[]; busy?: boolean;
  onCorrect: (c: Correction) => void; onRemove: (code: string) => void }) {
  const { t, lang } = useI18n();
  if (!symptoms.length) return <EmptyState>{t.check.noneFound}</EmptyState>;
  const base = (s: Symptom): Correction => ({ code: s.code, present: s.present, severity: s.severity, duration_days: s.duration_days, progression: s.progression, onset: s.onset });
  return (<ul className="space-y-3">{symptoms.map((s, i) => (
    <li key={`${s.code}-${s.present}`} className="animate-fadeUp rounded-lg border border-ink-100 p-3" style={{ animationDelay: `${Math.min(i, 8) * 40}ms` }}>
      <div className="flex flex-wrap items-center justify-between gap-2">
        <div className="flex items-center gap-2"><span className="font-medium">{lang === "my" ? s.name_my : s.name_en}</span>
          <Badge tone={s.present ? "teal" : "neutral"}>{s.present ? t.check.present : t.check.absent}</Badge></div>
        <Button size="sm" variant="ghost" disabled={busy} onClick={() => onRemove(s.code)}>{t.check.remove}</Button>
      </div>
      {s.original_text && <p className="mt-1 text-xs text-ink-500">{t.check.originalText}: “{s.original_text}”</p>}
      <div className="mt-3 grid gap-2 sm:grid-cols-3">
        <select aria-label={t.check.present} className="input" disabled={busy} value={String(s.present)} onChange={(e) => onCorrect({ ...base(s), present: e.target.value === "true" })}>
          <option value="true">{t.check.present}</option><option value="false">{t.check.absent}</option></select>
        {s.present && (<>
          <select aria-label={t.check.severity} className="input" disabled={busy} value={s.severity ?? ""} onChange={(e) => onCorrect({ ...base(s), severity: e.target.value || null })}>
            <option value="">{t.check.severity}: —</option>{(["mild", "moderate", "severe"] as const).map((v) => <option key={v} value={v}>{t.severity[v]}</option>)}</select>
          <input aria-label={t.check.duration} type="number" min={0} step="0.5" className="input" disabled={busy} placeholder={t.check.duration} defaultValue={s.duration_days ?? ""}
            onBlur={(e) => { const v = e.target.value === "" ? null : Number(e.target.value); if (v !== s.duration_days) onCorrect({ ...base(s), duration_days: v }); }} />
        </>)}
      </div>
    </li>))}</ul>);
}
