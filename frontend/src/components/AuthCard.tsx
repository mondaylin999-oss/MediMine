"use client";
import type { ReactNode } from "react";
import Link from "next/link";
import Logo from "@/components/Logo";
import { useI18n } from "@/lib/i18n";

/** Shared shell for the account screens: centred, branded and the same width as the forms. */
export default function AuthCard({ title, sub, children, footer }: {
  title: string; sub?: string; children: ReactNode; footer?: ReactNode;
}) {
  const { t } = useI18n();
  return (
    <div className="mx-auto flex min-h-[62vh] w-full max-w-[27rem] items-center">
      <div className="w-full rounded-2xl border border-ink-200 bg-surface p-6 shadow-lift sm:p-8">
        <Link href="/" className="mb-6 inline-flex items-center gap-2 title-4 text-ink-800">
          <Logo size={28} />{t.brand.name}
        </Link>
        <h1 className="heading-4 text-ink-900">{title}</h1>
        {sub && <p className="mt-2 body-6 text-ink-500">{sub}</p>}
        <div className="mt-6">{children}</div>
        {footer && <div className="mt-6 border-t border-ink-100 pt-4 body-6 text-ink-600">{footer}</div>}
      </div>
    </div>
  );
}
