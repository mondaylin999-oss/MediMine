"use client";
import type { ReactNode } from "react";
import { cx } from "./ui";

function Region({ label, className, children }: { label: string; className?: string; children: ReactNode }) {
  return (<div role="status" aria-busy="true" aria-live="polite" className={cx("animate-skeletonIn", className)}>
    <span className="sr-only">{label}</span>
    <div aria-hidden className="animate-pulse motion-reduce:animate-none">{children}</div>
  </div>);
}

function CardShell({ children, className }: { children: ReactNode; className?: string }) {
  return <div className={cx("rounded-xl2 border border-ink-100 bg-surface p-5 shadow-card", className)}>{children}</div>;
}

export function Skeleton({ className }: { className?: string }) {
  return <div className={cx("rounded-md bg-ink-200", className)} />;
}

export function SkeletonRows({ rows = 3, className }: { rows?: number; className?: string }) {
  return (<div aria-hidden className={cx("space-y-3 animate-skeletonIn", className)}>
    {Array.from({ length: rows }).map((_, i) => (<div key={i} className="flex items-center justify-between gap-4">
      <Skeleton className="h-4 w-2/3" /><Skeleton className="h-5 w-16 rounded-full" /></div>))}
  </div>);
}

// Auth gate only: a small centered hint while the session is restored, not a page layout.
export function GatePlaceholder({ label, className }: { label: string; className?: string }) {
  return (<Region label={label} className={cx("flex min-h-[45vh] items-center justify-center", className)}>
    <div className="flex items-center gap-3 rounded-xl2 border border-ink-100 bg-surface px-5 py-4 shadow-card">
      <Skeleton className="h-8 w-8 rounded-full" />
      <div className="space-y-2"><Skeleton className="h-3 w-28" /><Skeleton className="h-3 w-20" /></div>
    </div>
  </Region>);
}

export function ListSkeleton({ label, count = 3, className }: { label: string; count?: number; className?: string }) {
  return (<Region label={label} className={className}>
    <div className="space-y-3">{Array.from({ length: count }).map((_, i) => (<CardShell key={i}>
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div className="w-full max-w-sm space-y-2"><Skeleton className="h-4 w-1/2" /><Skeleton className="h-3 w-3/4" /></div>
        <div className="flex gap-2"><Skeleton className="h-6 w-16 rounded-full" /><Skeleton className="h-6 w-12 rounded-full" /></div>
      </div></CardShell>))}</div>
  </Region>);
}

export function CardGridSkeleton({ label, count = 6, className }: { label: string; count?: number; className?: string }) {
  return (<Region label={label} className={className}>
    <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">{Array.from({ length: count }).map((_, i) => (
      <CardShell key={i}><div className="space-y-3"><Skeleton className="h-5 w-2/3" /><Skeleton className="h-3 w-1/3" />
        <Skeleton className="h-3 w-full" /><Skeleton className="h-3 w-5/6" /></div></CardShell>))}</div>
  </Region>);
}

export function DetailSkeleton({ label, className }: { label: string; className?: string }) {
  return (<Region label={label} className={cx("mx-auto max-w-3xl space-y-4", className)}>
    <div className="space-y-2"><Skeleton className="h-8 w-1/2" /><Skeleton className="h-4 w-1/3" /></div>
    {[0, 1, 2].map((i) => (<CardShell key={i}><div className="space-y-3">
      <Skeleton className="h-5 w-1/3" /><Skeleton className="h-3 w-full" /><Skeleton className="h-3 w-11/12" /><Skeleton className="h-3 w-2/3" /></div></CardShell>))}
  </Region>);
}

export function FormSkeleton({ label, fields = 4, className }: { label: string; fields?: number; className?: string }) {
  return (<Region label={label} className={cx("mx-auto max-w-2xl space-y-4", className)}>
    <Skeleton className="h-8 w-1/3" />
    <CardShell><div className="grid gap-4 sm:grid-cols-2">{Array.from({ length: fields }).map((_, i) => (
      <div key={i} className="space-y-2"><Skeleton className="h-3 w-1/3" /><Skeleton className="h-9 w-full" /></div>))}</div></CardShell>
    <CardShell><div className="space-y-3"><Skeleton className="h-3 w-2/3" /><Skeleton className="h-3 w-1/2" /></div></CardShell>
  </Region>);
}

export function TableSkeleton({ label, rows = 5, className }: { label: string; rows?: number; className?: string }) {
  return (<Region label={label} className={className}>
    <div className="space-y-2"><div className="flex gap-3">{[0, 1, 2, 3].map((i) => <Skeleton key={i} className="h-3 flex-1" />)}</div>
      {Array.from({ length: rows }).map((_, i) => (<div key={i} className="flex gap-3 border-t border-ink-100 pt-2">
        {[0, 1, 2, 3].map((j) => <Skeleton key={j} className="h-4 flex-1" />)}</div>))}</div>
  </Region>);
}
