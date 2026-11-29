"use client";
import Link from "next/link";
import { Card, LinkButton } from "@/components/ui";
import { useI18n } from "@/lib/i18n";

export default function NotFound() {
  const { t } = useI18n();
  return (<Card className="animate-popIn mx-auto max-w-md py-10 text-center">
    <p className="text-4xl font-semibold text-ink-300" aria-hidden>404</p>
    <h1 className="h1 mt-3">{t.errors.notFoundTitle}</h1>
    <p className="mt-2 text-sm text-ink-600">{t.errors.notFoundBody}</p>
    <div className="mt-6 flex flex-wrap justify-center gap-2">
      <LinkButton href="/">{t.errors.home}</LinkButton>
      <LinkButton href="/check" variant="secondary">{t.nav.check}</LinkButton>
    </div>
    <p className="mt-6 text-xs text-ink-500">
      <Link className="underline" href="/assistant">{t.nav.assistant}</Link>
      {" · "}
      <Link className="underline" href="/medicines">{t.nav.medicines}</Link>
    </p>
  </Card>);
}
