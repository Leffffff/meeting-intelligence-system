import { Quote } from "lucide-react";

import type { Citation } from "@/api/chat";

interface CitationChipProps {
  citation: Citation;
  onClick: (citation: Citation) => void;
}

/** A clickable chip that opens the transcript side panel at the cited moment. */
export function CitationChip({ citation, onClick }: CitationChipProps) {
  return (
    <button
      type="button"
      onClick={() => onClick(citation)}
      className="inline-flex items-center gap-1.5 rounded-full border border-primary/30 bg-primary/5 px-2.5 py-1 text-xs font-medium text-primary transition-colors hover:bg-primary/10"
      title={citation.snippet}
    >
      <Quote className="size-3" />
      {citation.meeting_title} @ {citation.timestamp}
    </button>
  );
}
