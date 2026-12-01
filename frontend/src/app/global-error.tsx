"use client";
import { useEffect } from "react";
import en from "@/locales/en";

// Replaces the root layout when that layout itself fails, so there are no providers and no guaranteed
// Tailwind styles. Keep the markup dependency-free and English-only.
export default function GlobalError({ error, reset }: { error: Error & { digest?: string }; reset: () => void }) {
  const t = en;
  useEffect(() => { console.error("Application error:", error.name, error.digest ?? "(no digest)"); }, [error]);
  const text = { margin: "0 0 8px", color: "#4f5e70" } as const;
  return (<html lang="en">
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
