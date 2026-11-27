"use client";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { useState } from "react";
import { useAuth } from "@/lib/auth";
import { useI18n } from "@/lib/i18n";
import { cx } from "./ui";

export default function Header() {
  const { t, lang, setLang } = useI18n();
  const { user, logout } = useAuth();
  const path = usePathname();
  const [open, setOpen] = useState(false);
  const links = [
    { href: "/check", label: t.nav.check }, { href: "/medicines", label: t.nav.medicines },
    { href: "/healthcare", label: t.nav.finder }, { href: "/assistant", label: t.nav.assistant },
    ...(user ? [{ href: "/history", label: t.nav.history }] : []),
    ...(user && user.role !== "user" ? [{ href: "/admin", label: t.nav.admin }] : []),
  ];
  return (
    <header className="sticky top-0 z-30 border-b border-ink-100 bg-white/90 backdrop-blur">
      <div className="container-page flex h-16 items-center justify-between gap-4">
        <Link href="/" className="flex items-center gap-2 font-semibold text-ink-900">
          <span aria-hidden className="flex h-8 w-8 items-center justify-center rounded-lg bg-gradient-to-br from-brand-500 to-teal-500 text-white">M</span>
          {t.brand.name}
        </Link>
        <nav className="hidden items-center gap-1 lg:flex" aria-label="Main">
          {links.map((l) => (<Link key={l.href} href={l.href} className={cx("rounded-md px-3 py-2 text-sm", path?.startsWith(l.href) ? "bg-brand-50 text-brand-700" : "text-ink-600 hover:text-ink-900")}>{l.label}</Link>))}
        </nav>
        <div className="flex items-center gap-2">
          <div className="flex rounded-lg border border-ink-200 p-0.5 text-xs" role="group" aria-label="Language">
            {(["en", "my"] as const).map((l) => (<button key={l} onClick={() => setLang(l)} aria-pressed={lang === l}
              className={cx("rounded-md px-2 py-1", lang === l ? "bg-brand-600 text-white" : "text-ink-600")}>{l === "en" ? "EN" : "မြန်မာ"}</button>))}
          </div>
          {user ? (<>
            <Link href="/dashboard" className="hidden text-sm text-ink-600 hover:text-ink-900 sm:block">{t.nav.dashboard}</Link>
            <Link href="/settings" className="hidden text-sm text-ink-600 hover:text-ink-900 sm:block">{t.nav.settings}</Link>
            <button onClick={logout} className="text-sm text-ink-500 hover:text-ink-900">{t.nav.logout}</button>
          </>) : (<Link href="/login" className="text-sm font-medium text-brand-700">{t.nav.login}</Link>)}
          <button className="lg:hidden rounded-md p-2 text-ink-600" aria-label="Menu" aria-expanded={open} onClick={() => setOpen(!open)}>☰</button>
        </div>
      </div>
      {open && (<nav className="border-t border-ink-100 bg-white lg:hidden" aria-label="Mobile">
        <div className="container-page flex flex-col py-2">
          {[...links, ...(user ? [{ href: "/dashboard", label: t.nav.dashboard }, { href: "/settings", label: t.nav.settings }] : [{ href: "/signup", label: t.nav.signup }])].map((l) => (
            <Link key={l.href} href={l.href} onClick={() => setOpen(false)} className="rounded-md px-2 py-2 text-ink-700">{l.label}</Link>))}
        </div></nav>)}
    </header>
  );
}
