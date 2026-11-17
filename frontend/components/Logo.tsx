import { cn } from "@/lib/utils";

/**
 * A minimal chrome-and-emerald emblem: a bridge (setu) arc over a pulse line.
 * Deliberately abstract - no medical cross, no hospital iconography.
 */
export default function Logo({
  className,
  size = 36,
}: {
  className?: string;
  size?: number;
}) {
  return (
    <span
      className={cn(
        "relative inline-flex items-center justify-center rounded-xl chrome-border",
        className
      )}
      style={{ width: size, height: size }}
      aria-hidden="true"
    >
      <span className="chrome-surface absolute inset-[1px] rounded-[11px]" />
      <svg
        viewBox="0 0 24 24"
        width={size * 0.62}
        height={size * 0.62}
        fill="none"
        className="relative"
      >
        <path
          d="M3 17c2.5-5 5.5-7.5 9-7.5S18.5 12 21 17"
          stroke="#064E3B"
          strokeWidth="1.6"
          strokeLinecap="round"
        />
        <path
          d="M7.5 17C9 14 10.3 12.6 12 12.6s3 1.4 4.5 4.4"
          stroke="#10B981"
          strokeWidth="1.6"
          strokeLinecap="round"
        />
        <circle cx="12" cy="19.4" r="1.15" fill="#10B981" />
      </svg>
    </span>
  );
}
