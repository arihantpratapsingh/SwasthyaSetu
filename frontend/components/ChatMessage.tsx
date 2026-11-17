import { motion, useReducedMotion } from "framer-motion";
import { AlertCircle, RefreshCw, User, Sparkles } from "lucide-react";
import type { ChatMessageModel } from "@/lib/types";
import { cn, EVIDENCE_TONE_CLASSES, evidenceMeta } from "@/lib/utils";
import SourceCitation from "./SourceCitation";

/** Render **bold** and *italic* without injecting HTML. */
function InlineText({ text }: { text: string }) {
  const parts = text.split(/(\*\*[^*]+\*\*|\*[^*]+\*)/g).filter(Boolean);
  return (
    <>
      {parts.map((part, i) => {
        if (part.startsWith("**") && part.endsWith("**")) {
          return (
            <strong key={i} className="font-semibold text-charcoal">
              {part.slice(2, -2)}
            </strong>
          );
        }
        if (part.startsWith("*") && part.endsWith("*")) {
          return (
            <em key={i} className="italic">
              {part.slice(1, -1)}
            </em>
          );
        }
        return <span key={i}>{part}</span>;
      })}
    </>
  );
}

function RichText({ text }: { text: string }) {
  const lines = text.split(/\n+/).filter((l) => l.trim().length > 0);

  return (
    <div className="space-y-2">
      {lines.map((line, i) => {
        const trimmed = line.trim();
        const bullet = /^[-*•]\s+/.test(trimmed);
        const numbered = /^\d+[.)]\s+/.test(trimmed);

        if (bullet) {
          return (
            <div key={i} className="flex gap-2">
              <span
                className="mt-[7px] h-1.5 w-1.5 shrink-0 rounded-full bg-emerald"
                aria-hidden="true"
              />
              <p className="text-[14px] leading-relaxed">
                <InlineText text={trimmed.replace(/^[-*•]\s+/, "")} />
              </p>
            </div>
          );
        }

        if (numbered) {
          const num = trimmed.match(/^(\d+)[.)]/)?.[1];
          return (
            <div key={i} className="flex gap-2">
              <span className="mt-0.5 text-[13px] font-semibold text-emerald-deep">
                {num}.
              </span>
              <p className="text-[14px] leading-relaxed">
                <InlineText text={trimmed.replace(/^\d+[.)]\s+/, "")} />
              </p>
            </div>
          );
        }

        return (
          <p key={i} className="text-[14px] leading-relaxed">
            <InlineText text={trimmed} />
          </p>
        );
      })}
    </div>
  );
}

export default function ChatMessage({
  message,
  onRetry,
}: {
  message: ChatMessageModel;
  onRetry?: (prompt: string) => void;
}) {
  const reduce = useReducedMotion();
  const isUser = message.role === "user";
  const meta = evidenceMeta(message.evidenceStatus);
  const tone = EVIDENCE_TONE_CLASSES[meta.tone];
  const showEvidence = !isUser && !message.error && Boolean(message.evidenceStatus);
  const hasSources = !isUser && Boolean(message.sources?.length);

  return (
    <motion.div
      initial={reduce ? undefined : { opacity: 0, y: 10 }}
      animate={reduce ? undefined : { opacity: 1, y: 0 }}
      transition={{ duration: 0.32, ease: [0.22, 1, 0.36, 1] }}
      className={cn("flex w-full gap-3", isUser ? "justify-end" : "justify-start")}
    >
      {!isUser && (
        <span className="mt-1 hidden h-8 w-8 shrink-0 items-center justify-center rounded-full bg-emerald-deep text-white sm:inline-flex">
          <Sparkles className="h-4 w-4" aria-hidden="true" />
        </span>
      )}

      <div className={cn("min-w-0 max-w-[88%] sm:max-w-[78%]", isUser && "order-1")}>
        <div
          className={cn(
            "rounded-2xl px-4 py-3",
            isUser
              ? "rounded-br-md bg-emerald-deep text-white"
              : message.error
                ? "rounded-bl-md border border-red-200 bg-red-50 text-red-900"
                : "rounded-bl-md border border-chrome/60 bg-white text-charcoal shadow-[0_10px_30px_-24px_rgba(23,33,29,0.6)]"
          )}
        >
          {message.error ? (
            <div className="flex items-start gap-2">
              <AlertCircle className="mt-0.5 h-4 w-4 shrink-0" aria-hidden="true" />
              <div>
                <p className="text-[14px] leading-relaxed">{message.content}</p>
                {message.retryPrompt && onRetry && (
                  <button
                    type="button"
                    onClick={() => onRetry(message.retryPrompt as string)}
                    className="mt-2 inline-flex items-center gap-1.5 rounded-full border border-red-300 bg-white px-3 py-1.5 text-[12px] font-semibold text-red-800 transition-colors hover:bg-red-100"
                  >
                    <RefreshCw className="h-3 w-3" aria-hidden="true" />
                    Try again
                  </button>
                )}
              </div>
            </div>
          ) : isUser ? (
            <p className="whitespace-pre-wrap text-[14px] leading-relaxed text-white">
              {message.content}
            </p>
          ) : (
            <RichText text={message.content} />
          )}
        </div>

        {showEvidence && (
          <div
            className={cn(
              "mt-2 inline-flex items-center gap-1.5 rounded-full border px-2.5 py-1 text-[11px] font-semibold",
              tone.wrap,
              tone.text
            )}
          >
            <span className={cn("h-1.5 w-1.5 rounded-full", tone.dot)} />
            {meta.label}
          </div>
        )}

        {hasSources && (
          <div className="mt-3">
            <p className="mb-2 text-[10.5px] font-semibold uppercase tracking-[0.14em] text-charcoal/45">
              Sources
            </p>
            <ul className="space-y-2">
              {message.sources?.map((source, i) => (
                <SourceCitation key={`${source.title}-${i}`} source={source} />
              ))}
            </ul>
          </div>
        )}
      </div>

      {isUser && (
        <span className="mt-1 hidden h-8 w-8 shrink-0 items-center justify-center rounded-full border border-chrome/60 bg-white text-charcoal/70 sm:inline-flex">
          <User className="h-4 w-4" aria-hidden="true" />
        </span>
      )}
    </motion.div>
  );
}
