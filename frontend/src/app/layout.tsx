import type { Metadata } from "next";
import { cookies } from "next/headers";
import "./globals.css";
import Providers from "./providers";
import Header from "@/components/Header";
import Footer from "@/components/Footer";
import PageTransition from "@/components/PageTransition";
import en from "@/locales/en";
import my from "@/locales/my";
import { LANG_COOKIE, parseLang } from "@/lib/lang";

export const metadata: Metadata = {
  title: "MediMind — Understand Your Symptoms",
  description: "AI-assisted healthcare information and preliminary symptom assessment. Not a diagnosis.",
};

export default async function RootLayout({ children }: { children: React.ReactNode }) {
  const lang = parseLang((await cookies()).get(LANG_COOKIE)?.value);
  const skipLabel = (lang === "my" ? my : en).common.skipToContent;
  return (
    <html lang={lang}>
      <body className="min-h-screen font-sans">
        <Providers initialLang={lang}>
          <a href="#main" className="sr-only focus:not-sr-only focus:absolute focus:left-4 focus:top-4 focus:z-50 focus:rounded focus:bg-white focus:p-2">{skipLabel}</a>
          <Header />
          <main id="main" className="container-page py-8"><PageTransition>{children}</PageTransition></main>
          <Footer />
        </Providers>
      </body>
    </html>
  );
}
