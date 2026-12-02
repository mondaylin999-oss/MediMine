"use client";
import { useEffect, useState } from "react";
import { useI18n } from "@/lib/i18n";
import { cx } from "./ui";

const STORAGE_KEY = "mm_theme";

/** Follows the OS preference until the reader picks a theme, then remembers their choice. */
function initialDark(): boolean {
  if (typeof document === "undefined") return false;
  return document.documentElement.classList.contains("dark");
}

export default function ThemeToggle() {
  const { t } = useI18n();
  const [dark, setDark] = useState(false);

  // The inline script in the layout has already applied the class; mirror it on mount.
  useEffect(() => { setDark(initialDark()); }, []);

  const toggle = () => {
    const next = !dark;
    document.documentElement.classList.toggle("dark", next);
    try { localStorage.setItem(STORAGE_KEY, next ? "dark" : "light"); } catch { /* private mode */ }
    setDark(next);
  };

  return (
    <button type="button" onClick={toggle} aria-pressed={dark}
      aria-label={dark ? t.nav.themeToLight : t.nav.themeToDark} title={dark ? t.nav.themeToLight : t.nav.themeToDark}
      className={cx("flex h-11 w-11 items-center justify-center rounded-lg border border-ink-200 text-ink-600",
        "transition-[background-color,border-color,color] duration-300 ease-smooth hover:bg-ink-50 hover:text-ink-900")}>
      <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.75" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
        {dark
          ? <><circle cx="12" cy="12" r="4" /><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4" /></>
          : <path d="M20 14.5A8.5 8.5 0 0 1 9.5 4a8 8 0 1 0 10.5 10.5Z" />}
      </svg>
    </button>
  );
}
