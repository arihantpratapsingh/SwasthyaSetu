"use client";

import { Check } from "lucide-react";
import { useLanguage } from "./LanguageProvider";
import { cn } from "@/lib/utils";
import type { Language } from "@/lib/types";
import Reveal from "./Reveal";

const LANGUAGES: {
  value: Language;
  label: string;
  script: string;
  note: string;
}[] = [
  { value: "English", label: "English", script: "Aa", note: "Default" },
  { value: "Hindi", label: "हिन्दी", script: "हि", note: "Hindi" },
  { value: "Punjabi", label: "ਪੰਜਾਬੀ", script: "ਪੰ", note: "Punjabi" },
];

export default function LanguageSupport() {
  const { language, setLanguage } = useLanguage();

  return (
    <section className="relative py-20 sm:py-24">
      <div className="section-shell">
        <div className="grid gap-12 lg:grid-cols-[0.95fr_1.05fr] lg:items-center">
          <Reveal>
            <span className="eyebrow">Language</span>
            <h2 className="mt-5 font-display text-3xl font-semibold leading-[1.15] tracking-tight text-charcoal sm:text-[2.6rem]">
              Health Information Without Language Barriers.
            </h2>
            <p className="mt-5 max-w-md text-[15px] leading-relaxed text-charcoal/65">
              Choose the language you are most comfortable with. Selecting one
              here sets the language the assistant will answer in.
            </p>
            <p className="mt-4 text-sm text-charcoal/50" aria-live="polite">
              Currently answering in{" "}
              <span className="font-semibold text-emerald-deep">{language}</span>.
            </p>
          </Reveal>

          <Reveal delay={0.08}>
            <div
              role="radiogroup"
              aria-label="Answer language"
              className="grid gap-4 sm:grid-cols-3"
            >
              {LANGUAGES.map((lang) => {
                const active = language === lang.value;
                return (
                  <button
                    key={lang.value}
                    type="button"
                    role="radio"
                    aria-checked={active}
                    onClick={() => setLanguage(lang.value)}
                    className={cn(
                      "group relative overflow-hidden rounded-3xl chrome-border p-6 text-left transition-all duration-300",
                      active
                        ? "bg-white shadow-glow"
                        : "bg-white/70 hover:-translate-y-0.5 hover:bg-white"
                    )}
                  >
                    <span
                      className={cn(
                        "inline-flex h-11 w-11 items-center justify-center rounded-2xl font-display text-base font-semibold transition-colors",
                        active
                          ? "bg-emerald-deep text-white"
                          : "bg-chrome-light/70 text-charcoal/60"
                      )}
                      aria-hidden="true"
                    >
                      {lang.script}
                    </span>
                    <span className="mt-4 block font-display text-lg font-semibold text-charcoal">
                      {lang.label}
                    </span>
                    <span className="mt-0.5 block text-xs text-charcoal/50">
                      {lang.note}
                    </span>

                    {active && (
                      <span className="absolute right-4 top-4 inline-flex h-6 w-6 items-center justify-center rounded-full bg-emerald text-white">
                        <Check className="h-3.5 w-3.5" aria-hidden="true" />
                      </span>
                    )}
                  </button>
                );
              })}
            </div>
          </Reveal>
        </div>
      </div>
    </section>
  );
}
