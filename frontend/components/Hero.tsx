"use client";

import Link from "next/link";
import { motion, useReducedMotion } from "framer-motion";
import { ArrowRight, ShieldCheck, Languages, Sparkles } from "lucide-react";

export default function Hero() {
  const reduce = useReducedMotion();

  const fade = reduce
    ? {}
    : {
        initial: { opacity: 0, y: 22 },
        animate: { opacity: 1, y: 0 },
        transition: { duration: 0.7, ease: [0.22, 1, 0.36, 1] as const },
      };

  return (
    <section className="relative overflow-hidden pb-16 pt-10 sm:pb-24 sm:pt-16">
      {/* Ambient light field */}
      <div className="pointer-events-none absolute inset-0 -z-10" aria-hidden="true">
        <div className="absolute left-1/2 top-[-14rem] h-[34rem] w-[34rem] -translate-x-1/2 rounded-full bg-emerald/10 blur-[120px]" />
        <div className="absolute right-[-8rem] top-24 h-[22rem] w-[22rem] rounded-full bg-chrome-light/70 blur-[100px]" />
        <div className="absolute inset-x-0 top-0 h-full bg-[radial-gradient(ellipse_at_top,rgba(255,255,255,0.9),transparent_60%)]" />
      </div>

      <div className="section-shell grid items-center gap-14 lg:grid-cols-[1.05fr_0.95fr] lg:gap-10">
        {/* Copy */}
        <div className="relative">
          <motion.span {...fade} className="eyebrow">
            <Sparkles className="h-3.5 w-3.5 text-emerald" aria-hidden="true" />
            Verified public health AI
          </motion.span>

          <motion.h1
            {...fade}
            transition={{
              ...(fade as { transition?: object }).transition,
              delay: 0.06,
            }}
            className="mt-6 font-display text-[2.6rem] font-semibold leading-[1.06] tracking-[-0.03em] text-charcoal sm:text-6xl lg:text-[4.1rem]"
          >
            Your Health.
            <br />
            Your Language.
            <br />
            <span className="bg-gradient-to-br from-emerald-deep via-emerald to-emerald-deep bg-clip-text text-transparent">
              Verified Information.
            </span>
          </motion.h1>

          <motion.p
            {...fade}
            transition={{
              ...(fade as { transition?: object }).transition,
              delay: 0.14,
            }}
            className="mt-6 max-w-xl text-[15px] leading-relaxed text-charcoal/65 sm:text-base"
          >
            Making reliable public health information accessible to everyone.
            Ask questions, explore verified health information and learn with
            confidence.
          </motion.p>

          <motion.div
            {...fade}
            transition={{
              ...(fade as { transition?: object }).transition,
              delay: 0.22,
            }}
            className="mt-9 flex flex-col gap-3 sm:flex-row sm:items-center"
          >
            <Link href="/#chatbot" className="btn-primary">
              Start a Conversation
              <ArrowRight className="h-4 w-4" aria-hidden="true" />
            </Link>
            <Link href="/#what-we-do" className="btn-chrome">
              Discover SwasthyaSetu
            </Link>
          </motion.div>

          <motion.ul
            {...fade}
            transition={{
              ...(fade as { transition?: object }).transition,
              delay: 0.3,
            }}
            className="mt-10 flex flex-wrap items-center gap-x-6 gap-y-3 text-[13px] text-charcoal/55"
          >
            <li className="inline-flex items-center gap-2">
              <ShieldCheck className="h-4 w-4 text-emerald" aria-hidden="true" />
              WHO &amp; Government sources
            </li>
            <li className="inline-flex items-center gap-2">
              <Languages className="h-4 w-4 text-emerald" aria-hidden="true" />
              English · हिन्दी · ਪੰਜਾਬੀ
            </li>
          </motion.ul>
        </div>

        {/* Liquid chrome visual */}
        <motion.div
          initial={reduce ? undefined : { opacity: 0, scale: 0.94 }}
          animate={reduce ? undefined : { opacity: 1, scale: 1 }}
          transition={{ duration: 0.9, delay: 0.1, ease: [0.22, 1, 0.36, 1] }}
          className="relative mx-auto w-full max-w-[30rem]"
        >
          <div className="relative aspect-square">
            {/* Chrome orb stack */}
            <div className="absolute inset-0 rounded-full bg-[conic-gradient(from_140deg_at_50%_50%,#ffffff,#e6ebf0,#8a97a4,#f8fafc,#c9d1d9,#ffffff)] opacity-70 blur-[2px]" />

            <div className="absolute inset-[7%] overflow-hidden rounded-full border border-white/70 bg-gradient-to-br from-white via-offwhite to-chrome-light shadow-[0_40px_100px_-40px_rgba(6,78,59,0.5)]">
              <svg
                viewBox="0 0 400 400"
                className="h-full w-full"
                aria-hidden="true"
              >
                <defs>
                  <radialGradient id="mint" cx="35%" cy="25%" r="75%">
                    <stop offset="0%" stopColor="#ffffff" />
                    <stop offset="45%" stopColor="#D1FAE5" />
                    <stop offset="100%" stopColor="#10B981" stopOpacity="0.35" />
                  </radialGradient>
                  <linearGradient id="metal" x1="0" y1="0" x2="1" y2="1">
                    <stop offset="0%" stopColor="#ffffff" />
                    <stop offset="35%" stopColor="#C9D1D9" />
                    <stop offset="55%" stopColor="#8A97A4" />
                    <stop offset="100%" stopColor="#F8FAFC" />
                  </linearGradient>
                  <linearGradient id="deep" x1="0" y1="1" x2="1" y2="0">
                    <stop offset="0%" stopColor="#064E3B" />
                    <stop offset="100%" stopColor="#10B981" />
                  </linearGradient>
                </defs>

                <circle cx="200" cy="200" r="200" fill="url(#mint)" />

                {/* Fluid chrome ribbon */}
                <path
                  d="M-20 250 C 80 150, 150 320, 220 210 S 340 90, 430 190"
                  fill="none"
                  stroke="url(#metal)"
                  strokeWidth="34"
                  strokeLinecap="round"
                  opacity="0.95"
                />
                <path
                  d="M-20 250 C 80 150, 150 320, 220 210 S 340 90, 430 190"
                  fill="none"
                  stroke="#ffffff"
                  strokeWidth="8"
                  strokeLinecap="round"
                  opacity="0.55"
                />

                {/* Emerald signature curve */}
                <path
                  d="M40 300 C 120 300, 140 150, 200 150 S 280 300, 360 300"
                  fill="none"
                  stroke="url(#deep)"
                  strokeWidth="5"
                  strokeLinecap="round"
                  opacity="0.9"
                />
                <circle cx="200" cy="150" r="7" fill="#064E3B" />
                <circle cx="200" cy="150" r="14" fill="#10B981" opacity="0.22" />
              </svg>
            </div>

            {/* Floating chrome chips */}
            <motion.div
              animate={reduce ? undefined : { y: [0, -10, 0] }}
              transition={{ duration: 7, repeat: Infinity, ease: "easeInOut" }}
              className="absolute -left-3 top-[18%] rounded-2xl chrome-border bg-white/90 px-4 py-3 shadow-ambient backdrop-blur"
            >
              <p className="text-[10px] font-semibold uppercase tracking-[0.14em] text-charcoal/45">
                Evidence
              </p>
              <p className="mt-0.5 inline-flex items-center gap-1.5 text-[13px] font-semibold text-emerald-deep">
                <span className="h-1.5 w-1.5 rounded-full bg-emerald" />
                Verified
              </p>
            </motion.div>

            <motion.div
              animate={reduce ? undefined : { y: [0, 12, 0] }}
              transition={{
                duration: 8,
                repeat: Infinity,
                ease: "easeInOut",
                delay: 0.8,
              }}
              className="absolute -right-2 bottom-[22%] rounded-2xl chrome-border bg-white/90 px-4 py-3 shadow-ambient backdrop-blur"
            >
              <p className="text-[10px] font-semibold uppercase tracking-[0.14em] text-charcoal/45">
                Knowledge base
              </p>
              <p className="mt-0.5 text-[13px] font-semibold text-charcoal">
                WHO · MoHFW · NHM
              </p>
            </motion.div>
          </div>
        </motion.div>
      </div>
    </section>
  );
}
