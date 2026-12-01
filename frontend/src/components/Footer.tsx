"use client";
import Link from "next/link";
import { useI18n } from "@/lib/i18n";

export default function Footer() {
  const { t } = useI18n();
  return (<footer className="mt-16 border-t border-ink-100 bg-surface">
    <div className="container-page grid gap-4 py-8 text-sm text-ink-500 sm:grid-cols-2">
      <div><p className="font-medium text-ink-800">{t.brand.name}</p><p>{t.disclaimer.short}</p><p className="mt-1">{t.disclaimer.emergency}</p></div>
      <div className="flex flex-wrap gap-4 sm:justify-end">
        <Link href="/sources" className="transition-colors hover:text-ink-800">{t.common.sources}</Link><Link href="/settings" className="transition-colors hover:text-ink-800">{t.nav.settings}</Link>
      </div>
    </div></footer>);
}
