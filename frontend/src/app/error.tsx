"use client";
import { useEffect } from "react";
import { Button, Card, LinkButton } from "@/components/ui";
import { useI18n } from "@/lib/i18n";

// Catches render errors in any page below the root layout. Localized, and offers retry instead of a blank screen.
export default function ErrorPage({ error, reset }: { error: Error & { digest?: string }; reset: () => void }) {
  const { t } = useI18n();
  // Log the error type and digest only: messages can echo reported symptoms into the console.
  useEffect(() => { console.error("Page error:", error.name, error.digest ?? "(no digest)"); }, [error]);
  return (<Card className="animate-popIn mx-auto max-w-md py-10 text-center">
    <h1 className="h1">{t.errors.genericTitle}</h1>
    <p className="mt-2 text-sm text-ink-600">{t.errors.genericBody}</p>
    <div className="mt-6 flex flex-wrap justify-center gap-2">
      <Button onClick={() => reset()}>{t.common.retry}</Button>
      <LinkButton href="/" variant="secondary">{t.errors.home}</LinkButton>
    </div>
    {error.digest && <p className="mt-6 text-xs text-ink-400">{error.digest}</p>}
  </Card>);
}
