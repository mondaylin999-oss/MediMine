"use client";
import { Badge, LinkButton, Reveal } from "@/components/ui";
import TaglineReveal from "@/components/TaglineReveal";
import { useI18n } from "@/lib/i18n";

// Illustrative only: the card shows what a scored result looks like, never a real assessment.
const demoScores: [string, number][] = [["Common cold", 82], ["Influenza", 64], ["Other respiratory infection", 41]];

export default function Landing() {
  const { t } = useI18n();
  const benefits: [string, string][] = [
    [t.landing.f1t, t.landing.f1],
    [t.landing.f2t, t.landing.f2],
    [t.landing.f3t, t.landing.f3],
    [t.landing.f4t, t.landing.f4],
  ];
  const steps: [string, string][] = [
    [t.landing.s1t, t.landing.s1],
    [t.landing.s2t, t.landing.s2],
    [t.landing.s3t, t.landing.s3],
  ];
  const stats: [string, string][] = [
    [t.landing.stat1v, t.landing.stat1l],
    [t.landing.stat2v, t.landing.stat2l],
    [t.landing.stat3v, t.landing.stat3l],
    [t.landing.stat4v, t.landing.stat4l],
  ];

  return (
    <div>
      {/* Hero: one promise, one primary action, one proof signal, one visual. */}
      <section className="grid items-start gap-12 pt-6 lg:grid-cols-[1.25fr_.75fr] lg:gap-16 lg:pt-12">
        <div>
          <Reveal>
            <h1 className="heading-hero hero-gradient max-w-[680px] text-balance">
              {t.landing.heroLine1}{" "}
              <br className="hidden sm:block" />
              {t.landing.heroLine2}
            </h1>
          </Reveal>
          <Reveal delay={90}>
            <p className="mt-6 max-w-[680px] body-3 text-pretty text-ink-600">{t.landing.sub}</p>
          </Reveal>
          <Reveal delay={170} className="mt-8 flex flex-wrap items-center gap-3">
            <LinkButton href="/check" size="lg">{t.landing.start}</LinkButton>
            <LinkButton href="/assistant" size="lg" variant="secondary">{t.landing.learn}</LinkButton>
          </Reveal>
          <Reveal delay={240} className="mt-10 max-w-[680px]">
            <p className="caption-2 flex gap-3 text-ink-500">
              <span aria-hidden className="mt-2 h-0.5 w-6 shrink-0 rounded-full bg-teal-500" />
              {t.landing.proof}
            </p>
          </Reveal>
        </div>

        <Reveal delay={140}>
          <figure className="rounded-2xl border border-ink-200 bg-surface p-6 shadow-lift sm:p-8">
            <div className="flex flex-wrap items-center justify-between gap-2">
              <Badge tone="teal">{t.landing.screened}</Badge>
              <span className="caption-5 text-ink-500">{t.landing.illustrative}</span>
            </div>
            <p className="title-2 mt-6 text-pretty text-ink-900">{t.landing.sampleEn}</p>
            <div className="mt-6 border-t border-ink-200 pt-4">
              <p className="caption-3 text-ink-800">{t.results.scoreLabel}</p>
              {demoScores.map(([name, score], i) => (
                <div key={name} className="mt-3">
                  <div className="flex items-baseline justify-between gap-4">
                    <span className="body-6 text-ink-700">{name}</span>
                    <span className="body-4 tabular-nums text-ink-900">{score}</span>
                  </div>
                  <div className="mt-2 h-1 bg-ink-100">
                    <div className="h-full origin-left animate-growX bg-brand-600"
                      style={{ width: `${score}%`, animationDelay: `${420 + i * 110}ms` }} />
                  </div>
                </div>
              ))}
              <p className="mt-4 caption-5 text-pretty text-ink-500">{t.results.scoreNote}</p>
            </div>
          </figure>
        </Reveal>
      </section>

      {/* Tagline moment: its own section, not stacked under the hero. */}
      <section className="mt-24 border-t border-ink-200 pt-16">
        <TaglineReveal text={t.landing.tagline} className="tagline max-w-[680px] text-balance text-ink-900" />
      </section>

      {/* Benefits: outcomes, not feature names. */}
      <section className="mt-24" aria-labelledby="benefits-heading">
        <Reveal>
          <h2 id="benefits-heading" className="heading-3 text-balance text-ink-900">{t.landing.benefitsTitle}</h2>
          <p className="mt-2 max-w-[680px] body-3 text-pretty text-ink-600">{t.landing.benefitsSub}</p>
        </Reveal>
        <div className="mt-12 grid gap-x-16 gap-y-12 sm:grid-cols-2">
          {benefits.map(([title, body], i) => (
            <Reveal key={title} delay={Math.min(i * 70, 280)}>
              <div className="border-t border-ink-200 pt-4">
                <p className="caption-3 tabular-nums text-ink-500">{String(i + 1).padStart(2, "0")}</p>
                <h3 className="mt-2 heading-6 text-ink-900">{title}</h3>
                <p className="mt-2 body-6 text-pretty text-ink-600">{body}</p>
              </div>
            </Reveal>
          ))}
        </div>
      </section>

      {/* How it works: three steps. */}
      <section className="mt-24" aria-labelledby="how-heading">
        <Reveal>
          <h2 id="how-heading" className="heading-3 text-balance text-ink-900">{t.landing.howTitle}</h2>
          <p className="mt-2 max-w-[680px] body-3 text-pretty text-ink-600">{t.landing.howSub}</p>
        </Reveal>
        <ol className="mt-12 grid gap-12 md:grid-cols-3 md:gap-8">
          {steps.map(([title, body], i) => (
            <Reveal key={title} delay={Math.min(i * 90, 270)}>
              <li className="border-t border-ink-200 pt-4">
                <p className="heading-3 tabular-nums text-ink-300">{String(i + 1).padStart(2, "0")}</p>
                <h3 className="mt-2 heading-6 text-ink-900">{title}</h3>
                <p className="mt-2 body-6 text-pretty text-ink-600">{body}</p>
              </li>
            </Reveal>
          ))}
        </ol>
      </section>

      {/* Proof: real numbers from the repository evaluation. */}
      <section className="mt-24" aria-labelledby="proof-heading">
        <Reveal>
          <h2 id="proof-heading" className="heading-3 text-balance text-ink-900">{t.landing.proofTitle}</h2>
          <p className="mt-2 max-w-[680px] body-3 text-pretty text-ink-600">{t.landing.proofSub}</p>
        </Reveal>
        <dl className="mt-12 grid gap-8 sm:grid-cols-2 lg:grid-cols-4">
          {stats.map(([value, label]) => (
            <div key={label} className="border-t border-ink-300 pt-4">
              <dt className="sr-only">{label}</dt>
              <dd>
                <p className="heading-3 tabular-nums text-ink-900">{value}</p>
                <p className="mt-2 body-6 text-pretty text-ink-600">{label}</p>
              </dd>
            </div>
          ))}
        </dl>
      </section>

      {/* Objection handling. */}
      <section className="mt-24" aria-labelledby="faq-heading">
        <Reveal><h2 id="faq-heading" className="heading-3 text-balance text-ink-900">{t.landing.faqTitle}</h2></Reveal>
        <div className="mt-8 border-t border-ink-200">
          {t.landing.faq.map((item) => (
            <details key={item.q} className="group border-b border-ink-200 py-4">
              <summary className="title-3 flex cursor-pointer list-none items-center justify-between gap-4 text-balance text-ink-900 [&::-webkit-details-marker]:hidden">
                {item.q}
                <span aria-hidden className="shrink-0 text-ink-400 transition-transform duration-300 ease-smooth group-open:rotate-45">+</span>
              </summary>
              <p className="mt-2 max-w-[680px] body-6 text-pretty text-ink-600">{item.a}</p>
            </details>
          ))}
        </div>
      </section>

      {/* Final CTA: the same action as the top, no new offer. */}
      <section className="mt-24 rounded-3xl bg-ink-900 p-8 sm:p-12">
        <h2 className="heading-4 text-balance text-ink-50">{t.landing.finalTitle}</h2>
        <p className="mt-2 max-w-[680px] body-3 text-pretty text-ink-200">{t.landing.finalSub}</p>
        <div className="mt-8">
          <LinkButton href="/check" size="lg" variant="secondary">{t.landing.finalCta}</LinkButton>
        </div>
      </section>
    </div>
  );
}
