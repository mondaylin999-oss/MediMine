"use client";
import Logo from "@/components/Logo";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { useEffect, useState } from "react";
import { useAuth } from "@/lib/auth";
import { useI18n } from "@/lib/i18n";
import ThemeToggle from "@/components/ThemeToggle";
import { cx } from "./ui";

export default function Header() {
  const { t } = useI18n();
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
    { href: "/assistant", label: t.nav.assistant },
    ...(user ? [{ href: "/history", label: t.nav.history }] : []),
    ...(user && user.role !== "user" ? [{ href: "/admin", label: t.nav.admin }] : []),
  ];
  const mobileLinks = user
    ? [...links, { href: "/dashboard", label: t.nav.dashboard }, { href: "/settings", label: t.nav.settings }]
    : [...links, { href: "/signup", label: t.nav.signup }];

  return (
    <header className="sticky top-0 z-30 px-3 pt-3">
      {/* Resting state: a compact translucent bar that floats off the top edge. */}
      <div className={cx("mx-auto flex h-16 max-w-7xl items-center justify-between gap-4 rounded-2xl border px-3 backdrop-blur-xl",
        "transition-[background-color,border-color,box-shadow] duration-300 ease-smooth sm:px-4",
        scrolled || open ? "border-ink-200 bg-surface/85 shadow-card" : "border-ink-100 bg-surface/60")}>
        <Link href="/" className="group flex items-center gap-2 heading-6 text-ink-900">
          <Logo size={32} className="transition-transform duration-500 ease-smooth group-hover:-translate-y-0.5" />
          {t.brand.name}
        </Link>
        <nav className="hidden items-center gap-1 lg:flex" aria-label={t.nav.main}>
          {links.map((l) => (<Link key={l.href} href={l.href}
            className={cx("rounded-lg px-3 py-2 title-4 transition-colors duration-300 ease-smooth", path?.startsWith(l.href) ? "bg-brand-50 text-brand-700" : "text-ink-600 hover:bg-ink-50 hover:text-ink-900")}>{l.label}</Link>))}
        </nav>
        <div className="flex items-center gap-2">
          <ThemeToggle />
          {user ? (<>
            <Link href="/dashboard" className="hidden title-4 text-ink-600 transition-colors duration-300 hover:text-ink-900 sm:block">{t.nav.dashboard}</Link>
            <Link href="/settings" className="hidden title-4 text-ink-600 transition-colors duration-300 hover:text-ink-900 sm:block">{t.nav.settings}</Link>
            <button onClick={logout} className="title-4 text-ink-500 transition-colors duration-300 hover:text-ink-900">{t.nav.logout}</button>
          </>) : (<Link href="/login" className="hidden title-4 text-brand-700 transition-colors duration-300 hover:text-brand-800 sm:block">{t.nav.login}</Link>)}
          <button type="button" className="flex h-11 w-11 items-center justify-center rounded-lg text-ink-700 transition-colors duration-300 ease-smooth hover:bg-ink-50 lg:hidden"
            aria-label={t.nav.menu} aria-expanded={open} aria-controls="mobile-nav" onClick={() => setOpen(!open)}>
            {/* The two lines transform into a close mark instead of swapping icons. */}
            <span aria-hidden className="relative block h-4 w-5">
              <span className={cx("absolute left-0 top-1 h-0.5 w-5 rounded-full bg-current transition-transform duration-300 ease-smooth", open && "translate-y-[5px] rotate-45")} />
              <span className={cx("absolute bottom-1 left-0 h-0.5 w-5 rounded-full bg-current transition-transform duration-300 ease-smooth", open && "-translate-y-[5px] -rotate-45")} />
            </span>
          </button>
        </div>
      </div>

      {open && (
        <div id="mobile-nav" className="fixed inset-x-0 bottom-0 top-[5.5rem] z-20 overflow-y-auto bg-surface/95 backdrop-blur-2xl lg:hidden">
          <nav aria-label={t.nav.mobile} className="mx-auto flex max-w-7xl flex-col gap-2 px-4 py-6">
            {mobileLinks.map((l, i) => (
              <Link key={l.href} href={l.href} onClick={() => setOpen(false)}
                className="title-2 animate-fadeUp rounded-xl px-3 py-3 text-ink-800 transition-colors duration-300 hover:bg-ink-50"
                style={{ animationDelay: `${Math.min(i * 60, 400)}ms` }}>{l.label}</Link>
            ))}
            {!user && <Link href="/login" onClick={() => setOpen(false)} className="title-2 animate-fadeUp rounded-xl px-3 py-3 text-brand-700 transition-colors duration-300 hover:bg-brand-50" style={{ animationDelay: `${Math.min(mobileLinks.length * 60, 400)}ms` }}>{t.nav.login}</Link>}
          </nav>
        </div>
      )}
    </header>
  );
}
