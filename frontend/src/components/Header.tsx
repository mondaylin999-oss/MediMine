"use client";
import Logo from "@/components/Logo";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { useEffect, useState } from "react";
import { useAuth } from "@/lib/auth";
import { useI18n } from "@/lib/i18n";
import { cx } from "./ui";

export default function Header() {
  const { t, lang, setLang } = useI18n();
  const { user, logout } = useAuth();
  const path = usePathname();
  const [open, setOpen] = useState(false);
  const [scrolled, setScrolled] = useState(false);

  useEffect(() => {
    const onScroll = () => setScrolled(window.scrollY > 4);
    onScroll();
    window.addEventListener("scroll", onScroll, { passive: true });
    return () => window.removeEventListener("scroll", onScroll);
  }, []);
  // A route change replaces the page underneath, so never leave the mobile menu open over it.
  useEffect(() => { setOpen(false); }, [path]);

  const links = [
    { href: "/check", label: t.nav.check }, { href: "/medicines", label: t.nav.medicines },
    { href: "/healthcare", label: t.nav.finder }, { href: "/assistant", label: t.nav.assistant },
    ...(user ? [{ href: "/history", label: t.nav.history }] : []),
    ...(user && user.role !== "user" ? [{ href: "/admin", label: t.nav.admin }] : []),
  ];
  return (
    <header className={cx("sticky top-0 z-30 border-b backdrop-blur-md transition-[background-color,border-color,box-shadow] duration-300 ease-smooth",
      scrolled ? "border-ink-100 bg-white/85 shadow-[0_12px_30px_-20px_rgba(20,28,39,.45)]" : "border-transparent bg-white/60")}>
      <div className="container-page flex h-16 items-center justify-between gap-4">
        <Link href="/" className="group flex items-center gap-2 font-semibold text-ink-900">
          <Logo size={32} className="transition-transform duration-200 ease-smooth group-hover:-translate-y-0.5" />
          {t.brand.name}
        </Link>
        <nav className="hidden items-center gap-1 lg:flex" aria-label={t.nav.main}>
          {links.map((l) => (<Link key={l.href} href={l.href}
            className={cx("rounded-md px-3 py-2 text-sm transition-colors duration-150", path?.startsWith(l.href) ? "bg-brand-50 text-brand-700" : "text-ink-600 hover:bg-ink-50 hover:text-ink-900")}>{l.label}</Link>))}
        </nav>
        <div className="flex items-center gap-2">
          <div className="flex rounded-lg border border-ink-200 bg-white p-0.5 text-xs" role="group" aria-label={t.nav.language}>
            {(["en", "my"] as const).map((l) => (<button key={l} onClick={() => setLang(l)} aria-pressed={lang === l}
              className={cx("rounded-md px-2 py-1 transition-colors duration-200", lang === l ? "bg-brand-600 text-white" : "text-ink-600 hover:bg-ink-50")}>{l === "en" ? "EN" : "မြန်မာ"}</button>))}
          </div>
          {user ? (<>
            <Link href="/dashboard" className="hidden text-sm text-ink-600 transition-colors hover:text-ink-900 sm:block">{t.nav.dashboard}</Link>
            <Link href="/settings" className="hidden text-sm text-ink-600 transition-colors hover:text-ink-900 sm:block">{t.nav.settings}</Link>
            <button onClick={logout} className="text-sm text-ink-500 transition-colors hover:text-ink-900">{t.nav.logout}</button>
          </>) : (<Link href="/login" className="text-sm font-medium text-brand-700 transition-colors hover:text-brand-800">{t.nav.login}</Link>)}
          <button className="rounded-md p-2 text-ink-600 transition-colors hover:bg-ink-50 lg:hidden" aria-label={t.nav.menu} aria-expanded={open} onClick={() => setOpen(!open)}>☰</button>
        </div>
      </div>
      {open && (<nav className="animate-fadeIn border-t border-ink-100 bg-white lg:hidden" aria-label={t.nav.mobile}>
        <div className="container-page flex flex-col py-2">
          {[...links, ...(user ? [{ href: "/dashboard", label: t.nav.dashboard }, { href: "/settings", label: t.nav.settings }] : [{ href: "/signup", label: t.nav.signup }])].map((l, i) => (
            <Link key={l.href} href={l.href} onClick={() => setOpen(false)}
              className="animate-fadeUp rounded-md px-2 py-2 text-ink-700 transition-colors hover:bg-ink-50" style={{ animationDelay: `${i * 30}ms` }}>{l.label}</Link>))}
        </div></nav>)}
    </header>
  );
}
