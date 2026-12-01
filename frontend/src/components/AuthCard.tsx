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
      <div className="w-full rounded-xl2 border border-ink-200/80 bg-surface p-6 shadow-lift sm:p-8">
        <Link href="/" className="mb-7 inline-flex items-center gap-2.5 text-sm font-semibold tracking-tight text-ink-800">
          <Logo size={28} />{t.brand.name}
        </Link>
        <h1 className="text-2xl font-semibold tracking-tight text-ink-900 sm:text-[1.7rem]">{title}</h1>
        {sub && <p className="mt-2 text-sm leading-relaxed text-ink-500">{sub}</p>}
        <div className="mt-7">{children}</div>
        {footer && <div className="mt-7 border-t border-ink-100 pt-4 text-sm text-ink-600">{footer}</div>}
      </div>
    </div>
  );
}
