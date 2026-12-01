"use client";
import { LinkButton, Reveal } from "@/components/ui";
import { useI18n } from "@/lib/i18n";

// Illustrative only: the sheet shows what a scored result looks like, never a real assessment.
const demoScores: [string, number][] = [["Common cold", 82], ["Influenza", 64], ["Other respiratory infection", 41]];

export default function Landing() {
  const { t } = useI18n();
  const facts: [string, string][] = [
    [t.landing.f1t, t.landing.f1],
    [t.landing.f2t, t.landing.f2],
    [t.landing.f3t, t.landing.f3],
    [t.landing.f4t, t.landing.f4],
  ];
  return (<div>
    <section className="grid items-start gap-12 pt-2 lg:grid-cols-[1.05fr_.95fr] lg:gap-16 lg:pt-6">
      <div>
        <Reveal><h1 className="font-display text-[2.5rem] leading-[1.05] tracking-[-0.015em] text-ink-900 sm:text-[3.4rem]">{t.landing.hero}</h1></Reveal>
        <Reveal delay={90}><p className="mt-6 max-w-[46ch] text-lg leading-relaxed text-ink-600">{t.landing.sub}</p></Reveal>
        <Reveal delay={170} className="mt-8 flex flex-wrap gap-3">
          <LinkButton href="/check" size="lg">{t.landing.start}</LinkButton>
          <LinkButton href="/assistant" size="lg" variant="secondary">{t.landing.learn}</LinkButton>
        </Reveal>
        <Reveal delay={240}><p className="mt-10 max-w-[52ch] border-t border-ink-200 pt-4 text-sm leading-relaxed text-ink-600">{t.disclaimer.short} {t.disclaimer.emergency}</p></Reveal>
      </div>

      <Reveal delay={140}>
        <figure className="bg-white shadow-[0_20px_50px_-32px_rgba(18,58,79,.55)] ring-1 ring-ink-200/80">
          {/* The red rule marks where a check starts: danger signs are screened before anything is scored. */}
          <div aria-hidden className="h-[3px] bg-danger-700" />
          <div className="p-6 sm:p-8">
            <p lang="en" className="font-display text-xl leading-snug text-ink-900 sm:text-[1.6rem]">{t.landing.sampleEn}</p>
            <p lang="my" className="mt-4 border-l-2 border-ink-200 pl-4 font-display text-lg leading-[1.9] text-ink-700">{t.landing.sampleMy}</p>
            <div className="mt-7 border-t border-ink-200 pt-5">
              <div className="flex items-baseline justify-between gap-4">
                <p className="text-sm font-medium text-ink-800">{t.results.scoreLabel}</p>
                <p className="text-xs text-ink-500">{t.landing.illustrative}</p>
              </div>
              {demoScores.map(([name, score], i) => (<div key={name} className="mt-3">
                <div className="flex items-baseline justify-between gap-4 text-sm">
                  <span className="text-ink-700">{name}</span>
                  <span className="font-semibold tabular-nums text-ink-900">{score}</span>
                </div>
                <div className="mt-1.5 h-[3px] bg-ink-100">
                  <div className="h-full origin-left animate-growX bg-brand-800"
                    style={{ width: `${score}%`, animationDelay: `${420 + i * 110}ms` }} />
                </div>
              </div>))}
              <p className="mt-4 text-xs leading-relaxed text-ink-500">{t.results.scoreNote}</p>
            </div>
          </div>
        </figure>
      </Reveal>
    </section>

    <dl className="mt-20 border-t-2 border-ink-900">
      {facts.map(([label, body]) => (<div key={label} className="grid gap-1.5 border-b border-ink-200 py-6 sm:grid-cols-[14rem_1fr] sm:gap-10">
        <dt className="font-display text-xl leading-snug text-ink-900">{label}</dt>
        <dd className="max-w-[60ch] text-[15px] leading-relaxed text-ink-600">{body}</dd>
      </div>))}
    </dl>
  </div>);
}
