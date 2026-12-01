import type { Metadata } from "next";
import "./globals.css";
import Providers from "./providers";
import Header from "@/components/Header";
import Footer from "@/components/Footer";
import PageTransition from "@/components/PageTransition";
import en from "@/locales/en";

export const metadata: Metadata = {
  title: "MediMind — Understand Your Symptoms",
  description: "AI-assisted healthcare information and preliminary symptom assessment. Not a diagnosis.",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  const skipLabel = en.common.skipToContent;
  return (
    <html lang="en" suppressHydrationWarning>
      <body className="min-h-screen font-sans">
        {/* Apply the saved theme before first paint, so a dark-mode reader never sees a white flash. */}
        <script dangerouslySetInnerHTML={{ __html: "(function(){try{var s=localStorage.getItem('mm_theme');var d=s?s==='dark':window.matchMedia('(prefers-color-scheme: dark)').matches;if(d)document.documentElement.classList.add('dark');}catch(e){}})();" }} />
        <Providers>
          <a href="#main" className="sr-only focus:not-sr-only focus:absolute focus:left-4 focus:top-4 focus:z-50 focus:rounded focus:bg-surface focus:p-2">{skipLabel}</a>
          <Header />
          <main id="main" className="container-page py-8"><PageTransition>{children}</PageTransition></main>
          <Footer />
        </Providers>
      </body>
    </html>
  );
}
