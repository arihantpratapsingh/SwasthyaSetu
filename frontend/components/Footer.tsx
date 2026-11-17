import Link from "next/link";
import Logo from "./Logo";

export default function Footer() {
  const year = new Date().getFullYear();

  return (
    <footer className="relative mt-24 overflow-hidden border-t border-chrome/50 bg-white/70">
      <div
        className="pointer-events-none absolute -right-24 -top-24 h-64 w-64 rounded-full bg-emerald/10 blur-3xl"
        aria-hidden="true"
      />
      <div className="section-shell relative py-14">
        <div className="grid gap-10 sm:grid-cols-2 lg:grid-cols-[1.6fr_1fr_1fr]">
          <div>
            <Link href="/" className="inline-flex items-center gap-2.5">
              <Logo size={32} />
              <span className="font-display text-[16px] font-semibold text-charcoal">
                Swasthya<span className="text-emerald">Setu</span>
              </span>
            </Link>
            <p className="mt-4 max-w-sm text-sm leading-relaxed text-charcoal/65">
              An AI-powered public health awareness platform delivering
              trustworthy information from WHO and Government of India sources,
              across languages.
            </p>
          </div>

          <nav aria-label="Footer">
            <h2 className="text-[11px] font-semibold uppercase tracking-[0.16em] text-charcoal/45">
              Explore
            </h2>
            <ul className="mt-4 space-y-2.5 text-sm">
              <li>
                <Link
                  href="/"
                  className="text-charcoal/70 transition-colors hover:text-emerald-deep"
                >
                  Home
                </Link>
              </li>
              <li>
                <Link
                  href="/about"
                  className="text-charcoal/70 transition-colors hover:text-emerald-deep"
                >
                  About Us
                </Link>
              </li>
              <li>
                <Link
                  href="/about#contact"
                  className="text-charcoal/70 transition-colors hover:text-emerald-deep"
                >
                  Contact
                </Link>
              </li>
            </ul>
          </nav>

          <div>
            <h2 className="text-[11px] font-semibold uppercase tracking-[0.16em] text-charcoal/45">
              Reach us
            </h2>
            <ul className="mt-4 space-y-2.5 text-sm">
              <li>
                <a
                  href="mailto:SwasthyaSetu@gmail.com"
                  className="text-charcoal/70 transition-colors hover:text-emerald-deep"
                >
                  SwasthyaSetu@gmail.com
                </a>
              </li>
              <li>
                <a
                  href="tel:+915243781977"
                  className="text-charcoal/70 transition-colors hover:text-emerald-deep"
                >
                  +91 5243781977
                </a>
              </li>
            </ul>
          </div>
        </div>

        <div className="chrome-rule my-8" />

        <div className="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
          <p className="text-xs text-charcoal/55">
            © {year} SwasthyaSetu. All rights reserved.
          </p>
          <p className="max-w-xl text-xs leading-relaxed text-charcoal/55">
            Provides general public health information only and does not replace
            professional medical advice, diagnosis or treatment.
          </p>
        </div>
      </div>
    </footer>
  );
}
