import { ShieldCheck, Languages, Scale, HeartHandshake } from "lucide-react";
import Reveal from "./Reveal";

const FEATURES = [
  {
    icon: ShieldCheck,
    title: "Verified Information",
    body: "Answers are grounded in official government and WHO documents, so what you read traces back to a real source.",
  },
  {
    icon: Languages,
    title: "Multilingual Access",
    body: "Ask your question in English, Hindi or Punjabi and receive an answer in the same language.",
  },
  {
    icon: Scale,
    title: "Responsible AI",
    body: "When the knowledge base cannot support an answer, the system says so instead of inventing one.",
  },
  {
    icon: HeartHandshake,
    title: "Accessible Healthcare Awareness",
    body: "Complex public health guidance is rewritten in plain, understandable language for everyone.",
  },
];

export default function WhatWeDo() {
  return (
    <section id="what-we-do" className="relative scroll-mt-24 py-20 sm:py-28">
      <div className="section-shell">
        <Reveal className="max-w-2xl">
          <span className="eyebrow">What we do</span>
          <h2 className="mt-5 font-display text-3xl font-semibold leading-[1.15] tracking-tight text-charcoal sm:text-[2.6rem]">
            Making Health Information Accessible to Everyone.
          </h2>
          <p className="mt-5 text-[15px] leading-relaxed text-charcoal/65">
            SwasthyaSetu is an AI-powered public health awareness platform
            designed to provide accessible information using verified government
            and WHO resources.
          </p>
        </Reveal>

        <div className="mt-14 grid gap-5 sm:grid-cols-2">
          {FEATURES.map((feature, i) => {
            const Icon = feature.icon;
            return (
              <Reveal key={feature.title} delay={0.06 * i}>
                <article className="group relative h-full overflow-hidden rounded-3xl chrome-border bg-white p-7 shadow-[0_18px_50px_-38px_rgba(23,33,29,0.55)] transition-all duration-300 hover:-translate-y-1 hover:shadow-[0_28px_60px_-34px_rgba(6,78,59,0.35)]">
                  <div
                    className="pointer-events-none absolute -right-10 -top-10 h-28 w-28 rounded-full bg-emerald/10 opacity-0 blur-2xl transition-opacity duration-300 group-hover:opacity-100"
                    aria-hidden="true"
                  />
                  <span className="relative inline-flex h-12 w-12 items-center justify-center rounded-2xl chrome-border bg-gradient-to-br from-white to-chrome-light">
                    <Icon
                      className="h-5 w-5 text-emerald-deep"
                      aria-hidden="true"
                    />
                  </span>
                  <h3 className="relative mt-5 font-display text-lg font-semibold text-charcoal">
                    {feature.title}
                  </h3>
                  <p className="relative mt-2.5 text-sm leading-relaxed text-charcoal/60">
                    {feature.body}
                  </p>
                </article>
              </Reveal>
            );
          })}
        </div>
      </div>
    </section>
  );
}
