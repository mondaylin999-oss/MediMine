"use client";
import { createContext, useContext, useEffect, useState, type ReactNode } from "react";
import en, { type Dict } from "@/locales/en";
import my from "@/locales/my";

export type Lang = "en" | "my";
const dicts: Record<Lang, Dict> = { en, my };
const Ctx = createContext<{ lang: Lang; t: Dict; setLang: (l: Lang) => void }>({ lang: "en", t: en, setLang: () => {} });

export function I18nProvider({ children }: { children: ReactNode }) {
  const [lang, setLangState] = useState<Lang>("en");
  useEffect(() => {
    const saved = localStorage.getItem("mm_lang");
    if (saved === "en" || saved === "my") setLangState(saved);
  }, []);
  useEffect(() => { document.documentElement.lang = lang; }, [lang]);
  const setLang = (l: Lang) => { setLangState(l); localStorage.setItem("mm_lang", l); };
  return <Ctx.Provider value={{ lang, t: dicts[lang], setLang }}>{children}</Ctx.Provider>;
}
export const useI18n = () => useContext(Ctx);

/** Pick the localized field from an API record (e.g. name_en / name_my), falling back to English. */
export function loc<T extends Record<string, any>>(obj: T, field: string, lang: Lang): string {
  return (lang === "my" && obj[`${field}_my`]) || obj[`${field}_en`] || "";
}
