"use client";
import { useEffect } from "react";

// Replaces the root layout when that layout itself fails, so there are no providers, no i18n hook and no
// guaranteed Tailwind styles. Keep it dependency-free and bilingual (EN + MY) so it still reads correctly.
export default function GlobalError({ error, reset }: { error: Error & { digest?: string }; reset: () => void }) {
  useEffect(() => { console.error("Application error:", error.name, error.digest ?? "(no digest)"); }, [error]);
  const text = { margin: "0 0 8px", color: "#4f5e70" } as const;
  return (<html lang="en">
    <body style={{ margin: 0, background: "#f7f9fb", color: "#141c27", fontFamily: "system-ui, sans-serif" }}>
      <main style={{ maxWidth: 440, margin: "18vh auto", padding: "0 24px", textAlign: "center" }}>
        <h1 style={{ fontSize: 20, fontWeight: 600, margin: "0 0 12px" }}>Something went wrong</h1>
        <p lang="my" style={{ ...text, fontSize: 15, lineHeight: 1.8 }}>တစ်ခုခု မှားယွင်းသွားသည်။</p>
        <p style={{ ...text, fontSize: 14 }}>MediMind could not start. Nothing was saved or changed.</p>
        <p lang="my" style={{ ...text, fontSize: 14, margin: "0 0 24px" }}>ဘာမျှ မသိမ်းဆည်း၊ မပြောင်းလဲထားပါ။</p>
        <button type="button" onClick={() => reset()}
          style={{ padding: "10px 20px", borderRadius: 10, border: 0, background: "#16668c", color: "#fff", fontSize: 14, fontWeight: 500, cursor: "pointer" }}>
          Try again / ထပ်ကြိုးစားပါ
        </button>
        {error.digest && <p style={{ marginTop: 20, fontSize: 12, color: "#94a3b4" }}>{error.digest}</p>}
      </main>
    </body>
  </html>);
}
