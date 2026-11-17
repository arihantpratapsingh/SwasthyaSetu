import type { Metadata } from "next";
import {
  FileCheck2,
  ShieldCheck,
  Languages,
  ScanEye,
  Mail,
  Phone,
  ArrowRight,
} from "lucide-react";
import Link from "next/link";
import Reveal from "@/components/Reveal";
import ContactForm from "@/components/ContactForm";

export const metadata: Metadata = {
  title: "About & Contact — SwasthyaSetu",
  description:
    "Learn how SwasthyaSetu makes verified public health information accessible across languages, and get in touch with the team.",
};

const TRUST = [
  {
    icon: FileCheck2,
    title: "Official Information Sources",
    body: "Content is drawn from World Health Organization and Government of India publications, including the Ministry of Health and Family Welfare, NHM and NCVBDC.",
  },
  {
    icon: ShieldCheck,
    title: "Evidence-Based Responses",
    body: "Every answer is retrieved from the indexed knowledge base and shown alongside the documents it came from.",
  },
  {
    icon: Languages,
    title: "Multilingual Accessibility",
    body: "English, Hindi and Punjabi are supported so information is usable by more communities.",
  },
  {
    icon: ScanEye,
    title: "Responsible AI and Transparency",
    body: "When the evidence does not support a question, the assistant states that clearly rather than producing an unsupported answer.",
  },
];

export default function AboutPage() {
  return (
    <>
      {/* Intro */}
      <section className="relative overflow-hidden pb-16 pt-16 sm:pt-20">
        <div
          className="pointer-events-none absolute left-1/2 top-[-12rem] -z-10 h-[28rem] w-[28rem] -translate-x-1/2 rounded-full bg-emerald/10 blur-[120px]"
          aria-hidden="true"
        />
        <div className="section-shell">
          <Reveal className="max-w-3xl">
            <span className="eyebrow">About SwasthyaSetu</span>
            <h1 className="mt-5 font-display text-[2.2rem] font-semibold leading-[1.1] tracking-[-0.03em] text-charcoal sm:text-5xl">
              Bridging the Gap Between People and{" "}
              <span className="bg-gradient-to-br from-emerald-deep via-emerald to-emerald-deep bg-clip-text text-transparent">
                Reliable Health Information.
              </span>
            </h1>
            <div className="mt-7 space-y-5 text-[15px] leading-relaxed text-charcoal/65">
              <p>
                SwasthyaSetu is a public health awareness platform built to make
                trustworthy health information accessible, understandable and
                available across languages.
              </p>
              <p>
                We use AI-powered information retrieval to help people discover
                health information from verified government and World Health
                Organization resources.
              </p>
              <p>
                Our goal is to reduce misinformation and make public health
                awareness more accessible to communities.
              </p>
            </div>
          </Reveal>
        </div>
      </section>

      {/* Mission & Vision */}
      <section className="pb-8">
        <div className="section-shell grid gap-5 md:grid-cols-2">
          <Reveal>
            <article className="h-full rounded-3xl chrome-border bg-white p-8 shadow-[0_18px_50px_-40px_rgba(23,33,29,0.5)]">
              <h2 className="font-display text-xl font-semibold text-charcoal">
                Our Mission
              </h2>
              <p className="mt-3 text-[15px] leading-relaxed text-charcoal/65">
                To make accurate and understandable public health information
                accessible to everyone, regardless of language or location.
              </p>
            </article>
          </Reveal>

          <Reveal delay={0.08}>
            <article className="h-full rounded-3xl chrome-border bg-gradient-to-br from-emerald-deep to-[#0a5f49] p-8 text-white shadow-[0_24px_60px_-36px_rgba(6,78,59,0.9)]">
              <h2 className="font-display text-xl font-semibold">Our Vision</h2>
              <p className="mt-3 text-[15px] leading-relaxed text-emerald-mint/90">
                A world where everyone can access reliable health information
                and make better-informed decisions about their health.
              </p>
            </article>
          </Reveal>
        </div>
      </section>

      {/* Why trust */}
      <section className="py-16 sm:py-20">
        <div className="section-shell">
          <Reveal className="max-w-2xl">
            <span className="eyebrow">Transparency</span>
            <h2 className="mt-5 font-display text-3xl font-semibold leading-[1.15] tracking-tight text-charcoal sm:text-[2.4rem]">
              Why Trust SwasthyaSetu?
            </h2>
          </Reveal>

          <div className="mt-12 grid gap-5 sm:grid-cols-2">
            {TRUST.map((item, i) => {
              const Icon = item.icon;
              return (
                <Reveal key={item.title} delay={0.06 * i}>
                  <article className="group h-full rounded-3xl chrome-border bg-white/85 p-6 transition-all duration-300 hover:-translate-y-1 hover:shadow-[0_24px_54px_-32px_rgba(6,78,59,0.3)]">
                    <span className="inline-flex h-11 w-11 items-center justify-center rounded-2xl chrome-border bg-gradient-to-br from-white to-chrome-light">
                      <Icon className="h-5 w-5 text-emerald-deep" aria-hidden="true" />
                    </span>
                    <h3 className="mt-4 font-display text-base font-semibold text-charcoal">
                      {item.title}
                    </h3>
                    <p className="mt-2 text-sm leading-relaxed text-charcoal/60">
                      {item.body}
                    </p>
                  </article>
                </Reveal>
              );
            })}
          </div>
        </div>
      </section>

      {/* Contact */}
      <section id="contact" className="scroll-mt-24 pb-8">
        <div className="section-shell">
          <div className="chrome-border overflow-hidden rounded-4xl bg-white shadow-ambient">
            <div className="grid lg:grid-cols-[0.9fr_1.1fr]">
              {/* Details */}
              <div className="relative overflow-hidden bg-gradient-to-br from-emerald-deep via-[#07553f] to-[#064E3B] p-8 text-white sm:p-10">
                <div
                  className="pointer-events-none absolute -right-16 -top-16 h-48 w-48 rounded-full bg-emerald/30 blur-3xl"
                  aria-hidden="true"
                />
                <Reveal>
                  <h2 className="font-display text-3xl font-semibold leading-tight">
                    Let&apos;s Connect.
                  </h2>
                  <p className="mt-3 max-w-xs text-[14.5px] leading-relaxed text-emerald-mint/85">
                    Have questions, feedback or suggestions? We&apos;d love to
                    hear from you.
                  </p>

                  <ul className="mt-9 space-y-4">
                    <li>
                      <a
                        href="mailto:SwasthyaSetu@gmail.com"
                        className="group flex items-center gap-3 rounded-2xl border border-white/15 bg-white/5 px-4 py-3.5 transition-colors hover:bg-white/10"
                      >
                        <span className="inline-flex h-9 w-9 items-center justify-center rounded-xl bg-white/10">
                          <Mail className="h-4 w-4" aria-hidden="true" />
                        </span>
                        <span className="min-w-0">
                          <span className="block text-[10.5px] font-semibold uppercase tracking-[0.14em] text-emerald-mint/60">
                            Email
                          </span>
                          <span className="block truncate text-[13.5px] font-medium">
                            SwasthyaSetu@gmail.com
                          </span>
                        </span>
                      </a>
                    </li>
                    <li>
                      <a
                        href="tel:+915243781977"
                        className="group flex items-center gap-3 rounded-2xl border border-white/15 bg-white/5 px-4 py-3.5 transition-colors hover:bg-white/10"
                      >
                        <span className="inline-flex h-9 w-9 items-center justify-center rounded-xl bg-white/10">
                          <Phone className="h-4 w-4" aria-hidden="true" />
                        </span>
                        <span className="min-w-0">
                          <span className="block text-[10.5px] font-semibold uppercase tracking-[0.14em] text-emerald-mint/60">
                            Phone
                          </span>
                          <span className="block text-[13.5px] font-medium">
                            +91 5243781977
                          </span>
                        </span>
                      </a>
                    </li>
                  </ul>

                  <Link
                    href="/#chatbot"
                    className="mt-9 inline-flex items-center gap-2 rounded-full border border-white/25 px-5 py-2.5 text-[13px] font-semibold text-white transition-colors hover:bg-white/10"
                  >
                    Ask the assistant instead
                    <ArrowRight className="h-4 w-4" aria-hidden="true" />
                  </Link>
                </Reveal>
              </div>

              {/* Form */}
              <div className="p-8 sm:p-10">
                <Reveal delay={0.06}>
                  <h3 className="font-display text-lg font-semibold text-charcoal">
                    Send us a message
                  </h3>
                  <p className="mt-1.5 text-[13px] text-charcoal/55">
                    Fields are validated before your email app opens.
                  </p>
                  <div className="mt-6">
                    <ContactForm />
                  </div>
                </Reveal>
              </div>
            </div>
          </div>
        </div>
      </section>
    </>
  );
}
