"use client";
import Link from "next/link";
import { useI18n } from "@/lib/i18n";

const linkClass = "title-4 text-ink-500 transition-colors duration-300 ease-smooth hover:text-ink-800";

export default function Footer() {
  const { t } = useI18n();
  return (<footer className="mt-16 border-t border-ink-100 bg-surface">
    <div className="container-page grid gap-8 py-8 body-6 text-ink-500 sm:grid-cols-2">
      <div>
        <p className="title-3 text-ink-800">{t.brand.name}</p>
        <p className="mt-2">{t.disclaimer.short}</p>
        <p className="mt-1">{t.disclaimer.emergency}</p>
      </div>
      <div className="flex flex-wrap gap-6 sm:justify-end">
        <Link href="/sources" className={linkClass}>{t.common.sources}</Link>
        <Link href="/settings" className={linkClass}>{t.nav.settings}</Link>
        <Link href="/design" className={linkClass}>{t.common.design}</Link>
      </div>
    </div></footer>);
}
