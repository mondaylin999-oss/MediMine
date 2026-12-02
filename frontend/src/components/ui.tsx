"use client";
import Link from "next/link";
import { useEffect, useRef, useState, type ButtonHTMLAttributes, type ReactNode } from "react";
import { useI18n } from "@/lib/i18n";

const cx = (...c: (string | false | null | undefined)[]) => c.filter(Boolean).join(" ");
export { cx };

/** Colour and opacity shift at 300ms, position and scale at 500ms, always on the base curve. */
const motion = "transition-[background-color,border-color,color,box-shadow,transform] duration-300 ease-smooth";
const press = "active:scale-[0.98] disabled:active:scale-100";

type BtnProps = ButtonHTMLAttributes<HTMLButtonElement> & { variant?: "primary" | "secondary" | "ghost" | "danger"; size?: "sm" | "md" | "lg" };
const variants = {
  primary: "bg-brand-600 text-white hover:bg-brand-700 hover:shadow-md disabled:bg-ink-300 disabled:text-surface disabled:shadow-none",
  secondary: "border border-ink-200 bg-surface text-ink-800 hover:border-ink-300 hover:bg-ink-50",
  ghost: "text-brand-700 hover:bg-brand-50",
  danger: "bg-danger-600 text-white hover:bg-danger-700 hover:shadow-md",
};
// Main buttons: Spacing-200 vertical, Spacing-100 horizontal, never under a 44px target.
const sizes = {
  sm: "button-sm min-h-11 px-3 py-2",
  md: "button-md min-h-11 px-3 py-2",
  lg: "button-lg min-h-11 px-4 py-2",
};
export function Button({ variant = "primary", size = "md", className, ...p }: BtnProps) {
  return <button {...p} className={cx("inline-flex items-center justify-center gap-2 rounded-lg disabled:cursor-not-allowed", press, motion, variants[variant], sizes[size], className)} />;
}
export function LinkButton({ href, children, variant = "primary", size = "md", className }: { href: string; children: ReactNode; variant?: keyof typeof variants; size?: keyof typeof sizes; className?: string }) {
  return <Link href={href} className={cx("inline-flex items-center justify-center gap-2 rounded-lg", press, motion, variants[variant], sizes[size], className)}>{children}</Link>;
}
export function Card({ children, className, hover = false }: { children: ReactNode; className?: string; hover?: boolean }) {
  return <div className={cx("rounded-2xl border border-ink-100 bg-surface p-5 shadow-card",
    hover && "transition-[transform,border-color,box-shadow] duration-500 ease-smooth hover:-translate-y-1 hover:border-ink-200 hover:shadow-lift", className)}>{children}</div>;
}

/**
 * Scroll reveal: a short rise and fade the first time a section enters the viewport.
 * One IntersectionObserver per element, disconnected after it fires. Never replays.
 */
export function Reveal({ children, delay = 0, className }: { children: ReactNode; delay?: number; className?: string }) {
  const ref = useRef<HTMLDivElement>(null);
  const [shown, setShown] = useState(false);

  useEffect(() => {
    const el = ref.current;
    if (!el) return;
    if (typeof IntersectionObserver === "undefined") { setShown(true); return; }
    const io = new IntersectionObserver(([entry]) => {
      if (entry.isIntersecting) { setShown(true); io.disconnect(); }
    }, { threshold: 0.12, rootMargin: "0px 0px -8% 0px" });
    io.observe(el);
    return () => io.disconnect();
  }, []);

  return (
    <div ref={ref} className={cx("transition-[opacity,transform] duration-700 ease-smooth", shown ? "translate-y-0 opacity-100" : "translate-y-8 opacity-0", className)}
      style={delay ? { transitionDelay: `${delay}ms` } : undefined}>
      {children}
    </div>
  );
}
export function Badge({ children, tone = "neutral" }: { children: ReactNode; tone?: "neutral" | "brand" | "teal" | "warn" | "danger" }) {
  const tones = { neutral: "bg-ink-100 text-ink-700", brand: "bg-brand-50 text-brand-700", teal: "bg-teal-50 text-teal-700", warn: "bg-warn-100 text-warn-700", danger: "bg-danger-100 text-danger-700" };
  return <span className={cx("inline-flex items-center rounded-full px-3 py-1 caption-4", tones[tone])}>{children}</span>;
}
export function Spinner({ label }: { label?: string }) {
  return (<div role="status" className="flex items-center gap-3 text-ink-600">
    <span className="h-5 w-5 animate-spin rounded-full border-2 border-brand-200 border-t-brand-600" aria-hidden />
    <span className="body-6">{label}</span></div>);
}
export function ErrorState({ message, onRetry, retryLabel }: { message: string; onRetry?: () => void; retryLabel?: string }) {
  const { t } = useI18n();
  return (<div role="alert" className="animate-popIn rounded-xl border border-danger-100 bg-danger-50 p-4 body-6 text-danger-800">
    <p>{message}</p>{onRetry && <Button variant="secondary" size="sm" className="mt-3" onClick={onRetry}>{retryLabel ?? t.common.retry}</Button>}</div>);
}
export function EmptyState({ children }: { children: ReactNode }) {
  return <div className="animate-fadeIn rounded-xl border border-dashed border-ink-200 bg-surface p-8 text-center body-6 text-ink-500">{children}</div>;
}
export function Notice({ children, tone = "warn" }: { children: ReactNode; tone?: "warn" | "info" }) {
  return <div className={cx("animate-fadeIn rounded-lg border px-4 py-3 body-6", tone === "warn" ? "border-warn-100 bg-warn-50 text-warn-700" : "border-brand-100 bg-brand-50 text-brand-800")}>{children}</div>;
}
export function PageHeader({ title, sub, children }: { title: string; sub?: string; children?: ReactNode }) {
  return (<div className="mb-6 flex flex-wrap items-end justify-between gap-4"><div><h1 className="h1">{title}</h1>{sub && <p className="mt-1 max-w-2xl body-3 text-ink-600">{sub}</p>}</div>{children}</div>);
}
export function Steps({ steps, current }: { steps: string[]; current: number }) {
  const { t } = useI18n();
  // Scrolls inside its own strip, so a long step list can never widen the page on a small screen.
  return (<ol className="mb-6 -mx-1 flex items-center gap-2 overflow-x-auto px-1 pb-1 caption-5 [scrollbar-width:none] sm:body-6" aria-label={t.common.progress}>
    {steps.map((s, i) => (<li key={s} className="flex shrink-0 items-center gap-2" aria-current={i === current ? "step" : undefined}>
      <span className={cx("flex h-6 w-6 items-center justify-center rounded-full caption-3 transition-colors duration-300 ease-smooth", i < current ? "bg-teal-500 text-white" : i === current ? "bg-brand-600 text-white" : "bg-ink-200 text-ink-600")}>{i + 1}</span>
      <span className={cx("whitespace-nowrap transition-colors duration-300 ease-smooth", i === current ? "font-medium text-ink-900" : "text-ink-500")}>{s}</span>
      {i < steps.length - 1 && <span className={cx("mx-1 h-px w-4 shrink-0 transition-colors duration-300 sm:w-10", i < current ? "bg-teal-500" : "bg-ink-200")} />}</li>))}</ol>);
}
export function ReviewBadge({ status, label }: { status: string; label: string }) {
  return status === "approved" ? null : <Badge tone="warn">{label}</Badge>;
}
