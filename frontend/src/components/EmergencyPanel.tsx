"use client";
import Link from "next/link";
import type { Safety } from "@/lib/api";
import { useI18n } from "@/lib/i18n";

/** Visually unmistakable emergency warning. Rendered from the deterministic safety engine only. */
export default function EmergencyPanel({ safety, contacts = [] }: { safety: Safety; contacts?: { label: string; number: string }[] }) {
  const { t, lang } = useI18n();
  const triggers = safety.triggers.filter((x) => x.level === "emergency");
  return (
    <section role="alert" aria-live="assertive" className="relative isolate rounded-xl2 border-2 border-danger-600 bg-danger-50 p-6 shadow-card">
      <span aria-hidden className="pointer-events-none absolute inset-0 -z-10 animate-ringPulse rounded-xl2 border-2 border-danger-600 will-change-transform" />
      <div className="flex items-start gap-4">
        <span aria-hidden className="mt-1 flex h-10 w-10 shrink-0 items-center justify-center rounded-full bg-danger-600 text-xl font-bold text-white">!</span>
        <div className="space-y-3">
          <h2 className="text-xl font-bold text-danger-800">{t.emergency.title}</h2>
          <p className="text-lg font-semibold text-danger-800">{t.emergency.call}</p>
          <ul className="list-disc space-y-1 pl-5 text-danger-800">
            {triggers.map((tr) => (<li key={tr.rule_code}>{(lang === "my" && tr.message_my) || tr.message_en}</li>))}
          </ul>
          {contacts.length ? (<div className="flex flex-wrap gap-3">{contacts.map((c) => (
            <a key={c.number} href={`tel:${c.number}`} className="rounded-lg bg-danger-600 px-5 py-3 text-lg font-bold text-white hover:bg-danger-700">{c.label}: {c.number}</a>))}</div>)
            : <p className="font-medium text-danger-800">{t.emergency.noNumber}</p>}
          <p className="text-sm text-danger-700">{t.emergency.notSafe}</p>
          <Link href="/healthcare?category=hospital" className="inline-block rounded-lg border border-danger-600 bg-white px-4 py-2 font-medium text-danger-700">{t.emergency.findEr}</Link>
          {triggers.some((x) => x.rule_review_status !== "approved") && (<p className="text-xs text-danger-700">{t.emergency.ruleStatus}: {t.common.draft}</p>)}
        </div>
      </div>
    </section>
  );
}
