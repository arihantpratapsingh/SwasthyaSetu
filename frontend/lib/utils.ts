import { clsx, type ClassValue } from "clsx";
import { twMerge } from "tailwind-merge";
import type { EvidenceMeta } from "./types";

export function cn(...inputs: ClassValue[]) {
  return twMerge(clsx(inputs));
}

/**
 * Map the backend's evidence_status string onto a display label and tone.
 * The backend returns values such as "Verified evidence", "Insufficient
 * evidence", "Conflicting evidence" and "Potentially outdated evidence".
 */
export function evidenceMeta(status?: string | null): EvidenceMeta {
  const raw = (status || "").trim();
  const lower = raw.toLowerCase();

  if (!raw) {
    return { label: "Status unknown", tone: "unknown" };
  }

  if (lower.includes("insufficient") || lower.includes("error")) {
    return { label: raw, tone: "insufficient" };
  }

  if (
    lower.includes("conflict") ||
    lower.includes("outdated") ||
    lower.includes("potential") ||
    lower.includes("warning")
  ) {
    return { label: raw, tone: "caution" };
  }

  if (lower.includes("verified") || lower.includes("sufficient")) {
    return { label: raw, tone: "verified" };
  }

  return { label: raw, tone: "unknown" };
}

export const EVIDENCE_TONE_CLASSES: Record<
  EvidenceMeta["tone"],
  { wrap: string; dot: string; text: string }
> = {
  verified: {
    wrap: "bg-emerald/10 border-emerald/25",
    dot: "bg-emerald",
    text: "text-emerald-deep",
  },
  caution: {
    wrap: "bg-amber-50 border-amber-300/70",
    dot: "bg-amber-500",
    text: "text-amber-800",
  },
  insufficient: {
    wrap: "bg-red-50 border-red-300/70",
    dot: "bg-red-500",
    text: "text-red-800",
  },
  unknown: {
    wrap: "bg-chrome/15 border-chrome/50",
    dot: "bg-chrome-dark",
    text: "text-charcoal/70",
  },
};

export function newId(): string {
  if (typeof crypto !== "undefined" && "randomUUID" in crypto) {
    return crypto.randomUUID();
  }
  return `${Date.now()}-${Math.random().toString(16).slice(2)}`;
}
