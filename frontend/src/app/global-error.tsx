"use client";
import { useEffect, useState } from "react";
import en from "@/locales/en";
import my from "@/locales/my";
import { LANG_COOKIE, parseLang, type Lang } from "@/lib/lang";

/** Read the language cookie before the first render, so the page never paints in the wrong language. */
function cookieLang(): Lang {
  if (typeof document === "undefined") return "en";
  return parseLang(document.cookie.match(new RegExp(`(?:^|; )${LANG_COOKIE}=(en|my)`))?.[1]);
}

// Replaces the root layout when that layout itself fails, so there are no providers and no guaranteed
// Tailwind styles. Read the language cookie directly and keep the markup dependency-free.
export default function GlobalError({ error, reset }: { error: Error & { digest?: string }; reset: () => void }) {
  const [lang] = useState<Lang>(cookieLang);
  const t = lang === "my" ? my : en;
  useEffect(() => { console.error("Application error:", error.name, error.digest ?? "(no digest)"); }, [error]);
  const text = { margin: "0 0 8px", color: "#4f5e70" } as const;
  return (<html lang={lang}>
    <body style={{ margin: 0, background: "#f7f9fb", color: "#141c27", fontFamily: "system-ui, sans-serif" }}>
      <main style={{ maxWidth: 440, margin: "18vh auto", padding: "0 24px", textAlign: "center" }}>
        <h1 style={{ fontSize: 20, fontWeight: 600, margin: "0 0 12px" }}>{t.errors.genericTitle}</h1>
        <p style={{ ...text, fontSize: 14, lineHeight: 1.7 }}>{t.errors.genericBody}</p>
        <button type="button" onClick={() => reset()}
          style={{ marginTop: 16, padding: "10px 20px", borderRadius: 10, border: 0, background: "#16668c", color: "#fff", fontSize: 14, fontWeight: 500, cursor: "pointer" }}>
          {t.common.retry}
        </button>
        {error.digest && <p style={{ marginTop: 20, fontSize: 12, color: "#94a3b4" }}>{error.digest}</p>}
      </main>
    </body>
  </html>);
}
