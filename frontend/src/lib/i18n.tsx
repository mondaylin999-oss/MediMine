"use client";
import { createContext, useContext, useEffect, useState, type ReactNode } from "react";
import en, { type Dict } from "@/locales/en";
import my from "@/locales/my";
import { setDictLang } from "@/lib/dict";
import { LANG_COOKIE, type Lang } from "@/lib/lang";

export type { Lang };
const dicts: Record<Lang, Dict> = { en, my };
const Ctx = createContext<{ lang: Lang; t: Dict; setLang: (l: Lang) => void }>({ lang: "en", t: en, setLang: () => {} });

export function I18nProvider({ children, initialLang }: { children: ReactNode; initialLang: Lang }) {
  // The root layout reads the cookie, so the server-rendered first paint is already in the chosen language.
  const [lang, setLangState] = useState<Lang>(initialLang);
  // Sync during render: a child's mount effect can call the API before this provider's effect runs, and
  // the offline/backend error copy must already be in the chosen language.
  setDictLang(lang);
  useEffect(() => { document.documentElement.lang = lang; }, [lang]);
  const setLang = (l: Lang) => {
    setLangState(l);
    document.cookie = `${LANG_COOKIE}=${l}; path=/; max-age=31536000; samesite=lax`;
  };
  return <Ctx.Provider value={{ lang, t: dicts[lang], setLang }}>{children}</Ctx.Provider>;
}
export const useI18n = () => useContext(Ctx);

/** Pick the localized field from an API record (e.g. name_en / name_my), falling back to English. */
export function loc<T extends Record<string, any>>(obj: T, field: string, lang: Lang): string {
  return (lang === "my" && obj[`${field}_my`]) || obj[`${field}_en`] || "";
}
