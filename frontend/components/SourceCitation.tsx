import { ExternalLink, FileText } from "lucide-react";
import type { Source } from "@/lib/types";

export default function SourceCitation({ source }: { source: Source }) {
  const hasUrl = Boolean(source.url && source.url.trim().length > 0);

  return (
    <li className="rounded-xl border border-chrome/50 bg-white/80 p-3">
      <div className="flex items-start gap-2.5">
        <FileText
          className="mt-0.5 h-4 w-4 shrink-0 text-emerald-deep/70"
          aria-hidden="true"
        />
        <div className="min-w-0">
          <p className="text-[13px] font-semibold leading-snug text-charcoal">
            {source.title}
          </p>
          <p className="mt-0.5 text-[11.5px] text-charcoal/55">
            {[source.organization, source.publication_date]
              .filter(Boolean)
              .join(" · ")}
          </p>
          {hasUrl ? (
            <a
              href={source.url}
              target="_blank"
              rel="noopener noreferrer"
              className="mt-1.5 inline-flex items-center gap-1 text-[11.5px] font-medium text-emerald-deep underline decoration-emerald/40 underline-offset-2 hover:decoration-emerald"
            >
              Open original source
              <ExternalLink className="h-3 w-3" aria-hidden="true" />
            </a>
          ) : (
            <p className="mt-1.5 text-[11px] text-charcoal/40">
              No public link recorded for this source
            </p>
          )}
        </div>
      </div>
    </li>
  );
}
