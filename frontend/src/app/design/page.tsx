import type { Metadata } from "next";

export const metadata: Metadata = { title: "Design foundations", robots: { index: false, follow: false } };

// Token names and their aliases, kept in the same order as globals.css.
const system: [string, string][] = [
  ["Surface/Page", "--color-surface-page"],
  ["Surface/Primary", "--color-surface-primary"],
  ["Surface/Secondary", "--color-surface-secondary"],
  ["Surface/Tertiary", "--color-surface-tertiary"],
  ["Surface/Inverted", "--color-surface-inverted"],
  ["Surface/Info", "--color-surface-info"],
  ["Surface/Error", "--color-surface-error"],
  ["Surface/Error-subtle", "--color-surface-error-subtle"],
  ["Surface/Success", "--color-surface-success"],
  ["Surface/Warning", "--color-surface-warning"],
  ["Text/Primary", "--color-text-primary"],
  ["Text/Strong", "--color-text-strong"],
  ["Text/Secondary", "--color-text-secondary"],
  ["Text/Tertiary", "--color-text-tertiary"],
  ["Text/Inverted", "--color-text-inverted"],
  ["Text/Info", "--color-text-info"],
  ["Text/Error", "--color-text-error"],
  ["Text/Success", "--color-text-success"],
  ["Text/Warning", "--color-text-warning"],
  ["Border/Primary", "--color-border-primary"],
  ["Border/Secondary", "--color-border-secondary"],
  ["Border/Strong", "--color-border-strong"],
  ["Border/Focus", "--color-border-focus"],
  ["Action/Primary", "--color-action-primary"],
  ["Action/Primary-Hover", "--color-action-primary-hover"],
  ["Action/Primary-Click", "--color-action-primary-click"],
  ["Action/Primary-Disabled", "--color-action-primary-disabled"],
  ["Action/Error", "--color-action-error"],
  ["Icon/Default", "--color-icon-default"],
  ["Icon/Subtle", "--color-icon-subtle"],
];

const spacing = [0, 2, 4, 8, 12, 16, 24, 32, 40, 48, 64, 80, 96];
const radii = [0, 2, 4, 6, 8, 12, 16, 24, 999];
const styles: [string, string, string][] = [
  ["Heading 1", "heading-1", "60 / 60 · Semibold"],
  ["Heading 2", "heading-2", "48 / 48 · Semibold"],
  ["Heading 3", "heading-3", "36 / 40 · Semibold"],
  ["Heading 4", "heading-4", "30 / 36 · Semibold"],
  ["Heading 5", "heading-5", "24 / 32 · Semibold"],
  ["Heading 6", "heading-6", "20 / 28 · Semibold"],
  ["Title 2", "title-2", "18 / 28 · Medium"],
  ["Title 3", "title-3", "16 / 24 · Medium"],
  ["Title 4", "title-4", "14 / 20 · Medium"],
  ["Body 2", "body-2", "16 / 24 · Medium"],
  ["Body 3", "body-3", "16 / 24 · Regular"],
  ["Body 5", "body-5", "14 / 20 · Medium"],
  ["Body 6", "body-6", "14 / 20 · Regular"],
  ["Caption 3", "caption-3", "12 / 16 · Semibold"],
  ["Caption 5", "caption-5", "12 / 16 · Regular"],
];

function Swatches({ mode }: { mode: "Light" | "Dark" }) {
  return (
    <div className={mode === "Dark" ? "dark" : undefined}>
      <div className="rounded-2xl border border-ink-200 p-4 sm:p-6" style={{ backgroundColor: "rgb(var(--color-surface-page))" }}>
        <p className="caption-3 text-ink-500">{mode} mode</p>
        <ul className="mt-4 grid grid-cols-2 gap-2 sm:grid-cols-3">
          {system.map(([name, token]) => (
            <li key={name} className="flex items-center gap-2 rounded-lg border border-ink-200 p-2">
              <span aria-hidden className="h-8 w-8 shrink-0 rounded-md border border-ink-200" style={{ backgroundColor: `rgb(var(${token}))` }} />
              <span className="min-w-0">
                <span className="block caption-5 text-ink-900">{name}</span>
                <span className="block caption-5 break-all text-ink-500">{token}</span>
              </span>
            </li>
          ))}
        </ul>
      </div>
    </div>
  );
}

export default function DesignFoundations() {
  return (
    <div className="max-w-5xl">
      <h1 className="heading-3 text-ink-900">Design foundations</h1>
      <p className="mt-2 max-w-[680px] body-3 text-pretty text-ink-600">
        Two colour layers: Core Colors carry the raw palettes, Color System carries semantic roles with Light and Dark
        modes. Screens bind only to Color System tokens, so a rebrand touches one layer.
      </p>

      <section className="mt-12">
        <h2 className="heading-5 text-ink-900">Color System</h2>
        <div className="mt-4 grid gap-6 lg:grid-cols-2">
          <Swatches mode="Light" />
          <Swatches mode="Dark" />
        </div>
      </section>

      <section className="mt-12">
        <h2 className="heading-5 text-ink-900">Spacing</h2>
        <ul className="mt-4 space-y-2">
          {spacing.map((s) => (
            <li key={s} className="flex items-center gap-4">
              <span className="w-24 shrink-0 caption-5 tabular-nums text-ink-500">Spacing/{s}</span>
              <span aria-hidden className="h-2 rounded-sm bg-brand-600" style={{ width: `${s}px` }} />
              <span className="caption-5 tabular-nums text-ink-500">{s}px</span>
            </li>
          ))}
        </ul>
      </section>

      <section className="mt-12">
        <h2 className="heading-5 text-ink-900">Radius</h2>
        <ul className="mt-4 flex flex-wrap gap-4">
          {radii.map((r) => (
            <li key={r} className="flex flex-col items-center gap-2">
              <span aria-hidden className="h-16 w-16 border border-ink-300 bg-ink-100" style={{ borderRadius: `${r}px` }} />
              <span className="caption-5 tabular-nums text-ink-500">{r === 999 ? "full" : `${r}px`}</span>
            </li>
          ))}
        </ul>
        <p className="mt-4 max-w-[680px] caption-2 text-ink-600">
          Nested shapes: when a child sits inside a parent with a gap under 32px, the inner radius is the outer radius
          minus the gap, and never under 2px.
        </p>
      </section>

      <section className="mt-12">
        <h2 className="heading-5 text-ink-900">Text styles</h2>
        <ul className="mt-4 divide-y divide-ink-200 border-y border-ink-200">
          {styles.map(([name, cls, spec]) => (
            <li key={name} className="flex flex-wrap items-baseline justify-between gap-2 py-4">
              <span className={cls}>{name}</span>
              <span className="caption-5 text-ink-500">{cls} · {spec}</span>
            </li>
          ))}
        </ul>
      </section>

      <section className="mt-12">
        <h2 className="heading-5 text-ink-900">Motion</h2>
        <p className="mt-2 max-w-[680px] body-6 text-ink-600">
          Base curve <code className="font-mono">cubic-bezier(0.22, 1, 0.36, 1)</code>. Position and layout changes run
          500ms, colour and opacity 300ms. Reduced motion replaces movement with a plain appearance.
        </p>
      </section>
    </div>
  );
}
