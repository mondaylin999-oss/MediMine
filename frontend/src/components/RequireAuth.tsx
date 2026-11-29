"use client";
import Link from "next/link";
import type { ReactNode } from "react";
import { useAuth } from "@/lib/auth";
import { useI18n } from "@/lib/i18n";
import { Card } from "./ui";
import { GatePlaceholder } from "./skeleton";

export default function RequireAuth({ children, roles }: { children: ReactNode; roles?: string[] }) {
  const { user, ready } = useAuth();
  const { t } = useI18n();
  if (!ready) return <GatePlaceholder label={t.common.loading} />;
  if (!user) return (<Card className="mx-auto max-w-md text-center"><p className="mb-4 text-ink-700">{t.nav.login}</p>
    <Link className="font-medium text-brand-700" href="/login">{t.nav.login}</Link></Card>);
  // UI gating only — every protected endpoint enforces authorization on the server.
  if (roles && !roles.includes(user.role)) return <Card>{t.errors.forbidden}</Card>;
  return <>{children}</>;
}
