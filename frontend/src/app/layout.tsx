import type { Metadata } from "next";
import { Geist } from "next/font/google";
import "./globals.css";
import Providers from "./providers";
import Header from "@/components/Header";
import Footer from "@/components/Footer";
import PageTransition from "@/components/PageTransition";
import en from "@/locales/en";

const sans = Geist({ subsets: ["latin"], variable: "--font-geist-sans", display: "swap" });

const title = "MediMind — Understand Your Symptoms";
const description =
  "Describe your symptoms in your own words. MediMind checks for emergency warning signs first, explains possible causes, and tells you when to get care. Health information, not a diagnosis.";

export const metadata: Metadata = {
  metadataBase: new URL("https://medi-mine.vercel.app"),
  title: { default: title, template: "%s | MediMind" },
  description,
  applicationName: "MediMind",
  openGraph: { title, description, siteName: "MediMind", type: "website", images: [{ url: "/og.png", width: 1200, height: 630, alt: "MediMind" }] },
  twitter: { card: "summary_large_image", title, description, images: ["/og.png"] },
  robots: { index: true, follow: true },
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  const skipLabel = en.common.skipToContent;
  return (
    <html lang="en" className={sans.variable} suppressHydrationWarning>
      <body className="min-h-screen font-sans">
        {/* Apply the saved theme before first paint, so a dark-mode reader never sees a white flash. */}
        <script dangerouslySetInnerHTML={{ __html: "(function(){try{var s=localStorage.getItem('mm_theme');var d=s?s==='dark':window.matchMedia('(prefers-color-scheme: dark)').matches;if(d)document.documentElement.classList.add('dark');}catch(e){}})();" }} />
        <Providers>
          <a href="#main" className="sr-only focus:not-sr-only focus:absolute focus:left-4 focus:top-4 focus:z-50 focus:rounded-lg focus:bg-surface focus:p-2">{skipLabel}</a>
          <Header />
          <main id="main" className="container-page py-8 sm:py-12"><PageTransition>{children}</PageTransition></main>
          <Footer />
        </Providers>
      </body>
    </html>
  );
}
