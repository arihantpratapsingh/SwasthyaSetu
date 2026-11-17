"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { Menu, X, ArrowRight } from "lucide-react";
import Logo from "./Logo";
import { cn } from "@/lib/utils";

const LINKS = [
  { label: "Home", href: "/", match: "/" },
  { label: "About Us", href: "/about", match: "/about" },
  { label: "Contact", href: "/about#contact", match: "/about#contact" },
];

export default function Navbar() {
  const [open, setOpen] = useState(false);
  const [scrolled, setScrolled] = useState(false);
  const pathname = usePathname();

  useEffect(() => {
    const onScroll = () => setScrolled(window.scrollY > 12);
    onScroll();
    window.addEventListener("scroll", onScroll, { passive: true });
    return () => window.removeEventListener("scroll", onScroll);
  }, []);

  // Lock page scroll while the mobile sheet is open. The sheet closes itself
  // from each link's onClick, so no dependency on the route is needed here.
  useEffect(() => {
    document.body.style.overflow = open ? "hidden" : "";
    return () => {
      document.body.style.overflow = "";
    };
  }, [open]);

  return (
    <header
      className={cn(
        "sticky top-0 z-50 w-full transition-all duration-300",
        scrolled
          ? "border-b border-white/70 bg-white/80 backdrop-blur-xl shadow-[0_8px_30px_-24px_rgba(23,33,29,0.6)]"
          : "bg-transparent"
      )}
    >
      <nav
        aria-label="Primary"
        className="section-shell flex h-[72px] items-center justify-between"
      >
        <Link
          href="/"
          className="group flex items-center gap-2.5 rounded-xl py-1 pr-2"
          aria-label="SwasthyaSetu home"
        >
          <Logo />
          <span className="font-display text-[17px] font-semibold tracking-tight text-charcoal">
            Swasthya<span className="text-emerald">Setu</span>
          </span>
        </Link>

        <div className="hidden items-center gap-1 md:flex">
          {LINKS.map((link) => {
            const active =
              link.href === "/"
                ? pathname === "/"
                : pathname === link.match.split("#")[0];
            return (
              <Link
                key={link.label}
                href={link.href}
                className={cn(
                  "relative rounded-full px-4 py-2 text-sm font-medium transition-colors",
                  active
                    ? "text-emerald-deep"
                    : "text-charcoal/70 hover:text-charcoal"
                )}
              >
                {link.label}
                {active && (
                  <span className="absolute inset-x-4 -bottom-0.5 h-[2px] rounded-full bg-emerald/70" />
                )}
              </Link>
            );
          })}

          <Link href="/#chatbot" className="btn-primary ml-3 !px-5 !py-2.5">
            Get Started
            <ArrowRight className="h-4 w-4" aria-hidden="true" />
          </Link>
        </div>

        <button
          type="button"
          onClick={() => setOpen((v) => !v)}
          aria-expanded={open}
          aria-controls="mobile-menu"
          aria-label={open ? "Close menu" : "Open menu"}
          className="inline-flex h-11 w-11 items-center justify-center rounded-xl border border-chrome/60 bg-white/80 text-charcoal transition-colors hover:bg-white md:hidden"
        >
          {open ? (
            <X className="h-5 w-5" aria-hidden="true" />
          ) : (
            <Menu className="h-5 w-5" aria-hidden="true" />
          )}
        </button>
      </nav>

      {/* Mobile sheet */}
      <div
        id="mobile-menu"
        className={cn(
          "md:hidden overflow-hidden transition-[max-height,opacity] duration-300",
          open ? "max-h-96 opacity-100" : "max-h-0 opacity-0"
        )}
      >
        <div className="section-shell pb-5">
          <div className="chrome-border rounded-2xl bg-white/95 p-2 shadow-ambient">
            {LINKS.map((link) => (
              <Link
                key={link.label}
                href={link.href}
                onClick={() => setOpen(false)}
                className="block rounded-xl px-4 py-3 text-sm font-medium text-charcoal/80 transition-colors hover:bg-offwhite hover:text-charcoal"
              >
                {link.label}
              </Link>
            ))}
            <Link
              href="/#chatbot"
              onClick={() => setOpen(false)}
              className="btn-primary mt-1 w-full"
            >
              Get Started
              <ArrowRight className="h-4 w-4" aria-hidden="true" />
            </Link>
          </div>
        </div>
      </div>
    </header>
  );
}
