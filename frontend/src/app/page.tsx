"use client";
import { LinkButton, Card } from "@/components/ui";
import { useI18n } from "@/lib/i18n";

export default function Landing() {
  const { t } = useI18n();
  const f = [[t.landing.f1t, t.landing.f1], [t.landing.f2t, t.landing.f2], [t.landing.f3t, t.landing.f3], [t.landing.f4t, t.landing.f4]];
  return (<div className="space-y-14">
    <section className="grid items-center gap-10 pt-6 lg:grid-cols-2">
      <div className="space-y-5">
        <p className="text-sm font-medium uppercase tracking-wider text-teal-600">{t.brand.tagline}</p>
        <h1 className="text-4xl font-semibold leading-tight tracking-tight sm:text-5xl">{t.landing.hero}</h1>
        <p className="text-lg text-ink-600">{t.landing.sub}</p>
        <div className="flex flex-wrap gap-3"><LinkButton href="/check" size="lg">{t.landing.start}</LinkButton>
          <LinkButton href="/assistant" size="lg" variant="secondary">{t.landing.learn}</LinkButton></div>
        <p className="text-sm text-ink-500">{t.disclaimer.short} {t.disclaimer.emergency}</p>
      </div>
      <Card className="space-y-4 p-6">
        <div className="rounded-lg bg-ink-50 p-4 text-ink-700">“I have a headache and mild fever since yesterday.”</div>
        <div className="rounded-lg bg-ink-50 p-4 text-ink-700" lang="my">“အဖျားနည်းနည်းရှိပြီး လည်ချောင်းနာနေတယ်။”</div>
        <div className="space-y-2 rounded-lg border border-ink-100 p-4">
          <div className="flex justify-between text-sm"><span className="font-medium">{t.results.scoreLabel}</span><span className="text-ink-500">illustrative</span></div>
          {[["Common cold", 82], ["Influenza", 64], ["Other respiratory infection", 41]].map(([n, s]) => (<div key={n as string}>
            <div className="flex justify-between text-sm"><span>{n}</span><span className="font-semibold">{s}/100</span></div>
            <div className="h-2 rounded-full bg-ink-100"><div className="h-2 rounded-full bg-brand-500" style={{ width: `${s}%` }} /></div></div>))}
          <p className="text-xs text-ink-500">{t.results.scoreNote}</p>
        </div>
      </Card>
    </section>
    <section className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
      {f.map(([title, body]) => (<Card key={title}><h2 className="h2 mb-2">{title}</h2><p className="text-sm text-ink-600">{body}</p></Card>))}
    </section>
  </div>);
}
