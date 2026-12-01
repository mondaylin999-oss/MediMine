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
      className={cx("flex h-9 w-9 items-center justify-center rounded-lg border border-ink-200 text-ink-600",
        "transition-colors duration-150 hover:bg-ink-50 hover:text-ink-900")}>
      <span aria-hidden className="text-base leading-none">{dark ? "☀" : "☾"}</span>
    </button>
  );
}
