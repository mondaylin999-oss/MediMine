"use client";
import { LinkButton, Card, Reveal } from "@/components/ui";
import { useI18n } from "@/lib/i18n";

const demoScores: [string, number][] = [["Common cold", 82], ["Influenza", 64], ["Other respiratory infection", 41]];

export default function Landing() {
  const { t } = useI18n();
  const f = [[t.landing.f1t, t.landing.f1], [t.landing.f2t, t.landing.f2], [t.landing.f3t, t.landing.f3], [t.landing.f4t, t.landing.f4]];
  return (<div className="space-y-16">
    <section className="grid items-center gap-10 pt-8 lg:grid-cols-2 lg:gap-14">
      <div className="space-y-5">
        <Reveal><p className="text-sm font-medium uppercase tracking-wider text-teal-600">{t.brand.tagline}</p></Reveal>
        <Reveal delay={70}><h1 className="text-4xl font-semibold leading-[1.1] tracking-tight text-ink-900 sm:text-5xl">{t.landing.hero}</h1></Reveal>
        <Reveal delay={140}><p className="max-w-xl text-lg leading-relaxed text-ink-600">{t.landing.sub}</p></Reveal>
        <Reveal delay={210} className="flex flex-wrap gap-3">
          <LinkButton href="/check" size="lg">{t.landing.start}</LinkButton>
          <LinkButton href="/assistant" size="lg" variant="secondary">{t.landing.learn}</LinkButton>
        </Reveal>
        <Reveal delay={280}><p className="max-w-xl text-sm leading-relaxed text-ink-500">{t.disclaimer.short} {t.disclaimer.emergency}</p></Reveal>
      </div>
      <Reveal delay={180} className="relative">
        <div aria-hidden className="pointer-events-none absolute -inset-5 -z-10 rounded-[2rem] bg-gradient-to-br from-brand-100/80 via-white/10 to-teal-100/70 blur-2xl" />
        <Card className="space-y-4 p-6">
          <div className="rounded-lg bg-ink-50 p-4 text-ink-700">“I have a headache and mild fever since yesterday.”</div>
          <div className="rounded-lg bg-ink-50 p-4 text-ink-700" lang="my">“အဖျားနည်းနည်းရှိပြီး လည်ချောင်းနာနေတယ်။”</div>
          <div className="space-y-2 rounded-lg border border-ink-100 p-4">
            <div className="flex justify-between text-sm"><span className="font-medium">{t.results.scoreLabel}</span><span className="text-ink-500">illustrative</span></div>
            {demoScores.map(([n, s], i) => (<div key={n} className="space-y-1">
              <div className="flex justify-between text-sm"><span>{n}</span><span className="font-semibold tabular-nums">{s}/100</span></div>
              <div className="h-2 overflow-hidden rounded-full bg-ink-100">
                <div className="h-full origin-left animate-growX rounded-full bg-gradient-to-r from-brand-500 to-teal-500"
                  style={{ width: `${s}%`, animationDelay: `${520 + i * 110}ms` }} />
              </div>
            </div>))}
            <p className="pt-1 text-xs leading-relaxed text-ink-500">{t.results.scoreNote}</p>
          </div>
        </Card>
      </Reveal>
    </section>
    <section className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
      {f.map(([title, body], i) => (<Reveal key={title} delay={i * 80}>
        <Card hover className="h-full">
          <h2 className="h2 mb-2">{title}</h2>
          <p className="text-sm leading-relaxed text-ink-600">{body}</p>
        </Card>
      </Reveal>))}
    </section>
  </div>);
}
