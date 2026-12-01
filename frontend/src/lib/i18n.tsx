"use client";
import { createContext, useContext, type ReactNode } from "react";
import en, { type Dict } from "@/locales/en";

// MediMind ships in English. The provider stays so every component keeps one way to read copy, and
// the copy itself lives in a single dictionary.
const Ctx = createContext<{ t: Dict }>({ t: en });

export function I18nProvider({ children }: { children: ReactNode }) {
  return <Ctx.Provider value={{ t: en }}>{children}</Ctx.Provider>;
}

export const useI18n = () => useContext(Ctx);

/** Pick the English field from an API record (e.g. name_en, description_en). */
export function loc<T extends Record<string, any>>(obj: T, field: string): string {
  return obj[`${field}_en`] || "";
}
