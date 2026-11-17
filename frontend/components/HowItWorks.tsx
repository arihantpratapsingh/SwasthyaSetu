import { MessageCircleQuestion, ScanSearch, BookOpenCheck } from "lucide-react";
import Reveal from "./Reveal";

const STEPS = [
  {
    icon: MessageCircleQuestion,
    step: "01",
    title: "Ask",
    body: "Ask your public health question in your preferred language.",
  },
  {
    icon: ScanSearch,
    step: "02",
    title: "Verify",
    body: "SwasthyaSetu searches its official health knowledge base.",
  },
  {
    icon: BookOpenCheck,
    step: "03",
    title: "Understand",
    body: "Receive an understandable answer with supporting sources.",
  },
];

export default function HowItWorks() {
  return (
    <section className="relative py-20 sm:py-24">
      <div className="section-shell">
        <Reveal className="max-w-2xl">
          <span className="eyebrow">How it works</span>
          <h2 className="mt-5 font-display text-3xl font-semibold leading-[1.15] tracking-tight text-charcoal sm:text-[2.6rem]">
            Simple Questions. Verified Answers.
          </h2>
        </Reveal>

        <div className="relative mt-14">
          {/* Connecting chrome rail (desktop only) */}
          <div
            className="absolute left-0 right-0 top-[3.25rem] hidden h-px bg-gradient-to-r from-transparent via-chrome to-transparent md:block"
            aria-hidden="true"
          />

          <ol className="grid gap-6 md:grid-cols-3">
            {STEPS.map((item, i) => {
              const Icon = item.icon;
              return (
                <Reveal key={item.title} delay={0.08 * i} as="div">
                  <li className="relative flex h-full flex-col rounded-3xl chrome-border bg-white/80 p-7 backdrop-blur-sm">
                    <div className="flex items-center justify-between">
                      <span className="inline-flex h-12 w-12 items-center justify-center rounded-2xl bg-emerald-deep text-white shadow-[0_12px_26px_-14px_rgba(6,78,59,0.9)]">
                        <Icon className="h-5 w-5" aria-hidden="true" />
                      </span>
                      <span className="font-display text-sm font-semibold tracking-[0.18em] text-chrome-dark">
                        {item.step}
                      </span>
                    </div>
                    <h3 className="mt-6 font-display text-lg font-semibold text-charcoal">
                      {item.title}
                    </h3>
                    <p className="mt-2 text-sm leading-relaxed text-charcoal/60">
                      {item.body}
                    </p>
                  </li>
                </Reveal>
              );
            })}
          </ol>
        </div>
      </div>
    </section>
  );
}
