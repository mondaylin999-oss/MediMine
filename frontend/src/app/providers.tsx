"use client";
import type { ReactNode } from "react";
import { AuthProvider } from "@/lib/auth";
import { I18nProvider, type Lang } from "@/lib/i18n";

export default function Providers({ children, initialLang }: { children: ReactNode; initialLang: Lang }) {
  return <I18nProvider initialLang={initialLang}><AuthProvider>{children}</AuthProvider></I18nProvider>;
}
