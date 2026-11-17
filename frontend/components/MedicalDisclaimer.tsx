import { Info } from "lucide-react";

export default function MedicalDisclaimer() {
  return (
    <aside
      role="note"
      className="mt-6 flex items-start gap-3 rounded-2xl border border-chrome/60 bg-offwhite/80 p-4"
    >
      <Info
        className="mt-0.5 h-4 w-4 shrink-0 text-charcoal/45"
        aria-hidden="true"
      />
      <p className="text-[12px] leading-relaxed text-charcoal/60">
        SwasthyaSetu provides general public health awareness information based
        on verified sources. It does not replace professional medical advice,
        diagnosis or treatment. For personal medical concerns, consult a
        qualified healthcare professional.
      </p>
    </aside>
  );
}
