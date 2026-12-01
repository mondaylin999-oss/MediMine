"use client";
import Link from "next/link";
import type { ButtonHTMLAttributes, ReactNode } from "react";
import { useI18n } from "@/lib/i18n";

const cx = (...c: (string | false | null | undefined)[]) => c.filter(Boolean).join(" ");
export { cx };

const motion = "transition duration-150 ease-smooth";
const press = "active:translate-y-px disabled:active:translate-y-0";

type BtnProps = ButtonHTMLAttributes<HTMLButtonElement> & { variant?: "primary" | "secondary" | "ghost" | "danger"; size?: "sm" | "md" | "lg" };
const variants = {
  primary: "bg-brand-600 text-white shadow-sm hover:bg-brand-700 hover:shadow-md disabled:bg-ink-300 disabled:shadow-none",
  secondary: "bg-surface text-ink-800 border border-ink-200 hover:border-ink-300 hover:bg-ink-50",
  ghost: "text-brand-700 hover:bg-brand-50",
  danger: "bg-danger-600 text-white shadow-sm hover:bg-danger-700 hover:shadow-md",
};
const sizes = { sm: "px-3 py-1.5 text-sm", md: "px-4 py-2 text-sm", lg: "px-6 py-3 text-base" };
export function Button({ variant = "primary", size = "md", className, ...p }: BtnProps) {
  return <button {...p} className={cx("inline-flex items-center justify-center gap-2 rounded-lg font-medium disabled:cursor-not-allowed", press, motion, variants[variant], sizes[size], className)} />;
}
export function LinkButton({ href, children, variant = "primary", size = "md", className }: { href: string; children: ReactNode; variant?: keyof typeof variants; size?: keyof typeof sizes; className?: string }) {
  return <Link href={href} className={cx("inline-flex items-center justify-center gap-2 rounded-lg font-medium", press, motion, variants[variant], sizes[size], className)}>{children}</Link>;
}
export function Card({ children, className, hover = false }: { children: ReactNode; className?: string; hover?: boolean }) {
  return <div className={cx("rounded-xl2 border border-ink-100 bg-surface p-5 shadow-card",
    hover && "transition duration-200 ease-smooth hover:-translate-y-0.5 hover:border-ink-200 hover:shadow-lift", className)}>{children}</div>;
}
/** Fades and lifts its children in on mount; used for staggered entrances. */
export function Reveal({ children, delay = 0, className }: { children: ReactNode; delay?: number; className?: string }) {
  return <div className={cx("animate-fadeUp", className)} style={delay ? { animationDelay: `${delay}ms` } : undefined}>{children}</div>;
}
export function Badge({ children, tone = "neutral" }: { children: ReactNode; tone?: "neutral" | "brand" | "teal" | "warn" | "danger" }) {
  const tones = { neutral: "bg-ink-100 text-ink-700", brand: "bg-brand-50 text-brand-700", teal: "bg-teal-50 text-teal-700", warn: "bg-warn-100 text-warn-700", danger: "bg-danger-100 text-danger-700" };
  return <span className={cx("inline-flex items-center rounded-full px-2.5 py-0.5 text-xs font-medium", tones[tone])}>{children}</span>;
}
export function Spinner({ label }: { label?: string }) {
  return (<div role="status" className="animate-fadeIn flex items-center gap-3 text-ink-600">
    <span className="h-5 w-5 animate-spin rounded-full border-2 border-brand-200 border-t-brand-600" aria-hidden />
    <span className="text-sm">{label}</span></div>);
}
export function ErrorState({ message, onRetry, retryLabel }: { message: string; onRetry?: () => void; retryLabel?: string }) {
  const { t } = useI18n();
  return (<div role="alert" className="animate-popIn rounded-xl border border-danger-100 bg-danger-50 p-4 text-sm text-danger-800">
    <p>{message}</p>{onRetry && <Button variant="secondary" size="sm" className="mt-3" onClick={onRetry}>{retryLabel ?? t.common.retry}</Button>}</div>);
}
export function EmptyState({ children }: { children: ReactNode }) {
  return <div className="animate-fadeIn rounded-xl border border-dashed border-ink-200 bg-surface p-8 text-center text-sm text-ink-500">{children}</div>;
}
export function Notice({ children, tone = "warn" }: { children: ReactNode; tone?: "warn" | "info" }) {
  return <div className={cx("animate-fadeIn rounded-lg border px-4 py-3 text-sm", tone === "warn" ? "border-warn-100 bg-warn-50 text-warn-700" : "border-brand-100 bg-brand-50 text-brand-800")}>{children}</div>;
}
export function PageHeader({ title, sub, children }: { title: string; sub?: string; children?: ReactNode }) {
  return (<div className="mb-6 flex flex-wrap items-end justify-between gap-4"><div><h1 className="h1">{title}</h1>{sub && <p className="mt-1 max-w-2xl text-ink-600">{sub}</p>}</div>{children}</div>);
}
export function Steps({ steps, current }: { steps: string[]; current: number }) {
  const { t } = useI18n();
  // Scrolls inside its own strip, so a long step list can never widen the page on a small screen.
  return (<ol className="mb-6 -mx-1 flex items-center gap-2 overflow-x-auto px-1 pb-1 text-xs [scrollbar-width:none] sm:text-sm" aria-label={t.common.progress}>
    {steps.map((s, i) => (<li key={s} className="flex shrink-0 items-center gap-2" aria-current={i === current ? "step" : undefined}>
      <span className={cx("flex h-6 w-6 items-center justify-center rounded-full text-xs font-semibold transition-colors duration-300 ease-smooth", i < current ? "bg-teal-500 text-white" : i === current ? "bg-brand-600 text-white" : "bg-ink-200 text-ink-600")}>{i + 1}</span>
      <span className={cx("whitespace-nowrap transition-colors duration-300", i === current ? "font-medium text-ink-900" : "text-ink-500")}>{s}</span>
      {i < steps.length - 1 && <span className={cx("mx-1 h-px w-4 shrink-0 transition-colors duration-300 sm:w-10", i < current ? "bg-teal-500" : "bg-ink-200")} />}</li>))}</ol>);
}
export function ReviewBadge({ status, label }: { status: string; label: string }) {
  return status === "approved" ? null : <Badge tone="warn">{label}</Badge>;
}
