import { useEffect, useMemo, useRef } from "react";

import type { Citation } from "@/api/chat";
import type { TranscriptTurn } from "@/api/transcript";
import { ErrorState } from "@/components/layout/ErrorState";
import {
  Sheet,
  SheetContent,
  SheetDescription,
  SheetTitle,
} from "@/components/ui/sheet";
import { Skeleton } from "@/components/ui/skeleton";
import { useTranscript } from "@/hooks/useTranscript";
import { parseTimestamp } from "@/lib/format";
import { cn } from "@/lib/utils";

interface CitationSheetProps {
  citation: Citation | null;
  onClose: () => void;
}

/** Index of the transcript turn that best matches the cited timestamp. */
function findCitedIndex(turns: TranscriptTurn[], timestamp: string): number {
  const target = parseTimestamp(timestamp);
  if (target < 0) return -1;
  let best = -1;
  for (let i = 0; i < turns.length; i += 1) {
    const turn = turns[i];
    if (turn && turn.seconds <= target) best = i;
    else break;
  }
  return best;
}

/** Slide-over panel showing the transcript around a citation, scrolled + highlighted. */
export function CitationSheet({ citation, onClose }: CitationSheetProps) {
  const meetingId = citation?.meeting_id ?? null;
  const { data, isLoading, isError, error, refetch } = useTranscript(meetingId);
  const highlightRef = useRef<HTMLLIElement>(null);

  const turns = data?.turns ?? [];
  const citedIndex = useMemo(
    () => (citation ? findCitedIndex(turns, citation.timestamp) : -1),
    [turns, citation],
  );

  // Scroll the highlighted turn into view once the transcript has loaded.
  useEffect(() => {
    if (highlightRef.current) {
      highlightRef.current.scrollIntoView({ block: "center" });
    }
  }, [citedIndex, data]);

  return (
    <Sheet open={citation !== null} onOpenChange={(open) => !open && onClose()}>
      <SheetContent>
        <div className="border-b px-6 py-4">
          <SheetTitle>{citation?.meeting_title ?? "Transcript"}</SheetTitle>
          <SheetDescription>Cited at {citation?.timestamp}</SheetDescription>
        </div>

        <div className="flex-1 overflow-y-auto px-6 py-4">
          {isLoading ? (
            <div className="space-y-3">
              {[0, 1, 2, 3, 4].map((i) => (
                <Skeleton key={i} className="h-10 w-full" />
              ))}
            </div>
          ) : isError ? (
            <ErrorState
              title="Couldn't load transcript"
              message={error instanceof Error ? error.message : "Unknown error"}
              onRetry={() => void refetch()}
            />
          ) : (
            <ol className="space-y-3">
              {turns.map((turn, index) => {
                const highlighted = index === citedIndex;
                return (
                  <li
                    key={`${turn.timestamp}-${index}`}
                    ref={highlighted ? highlightRef : undefined}
                    className={cn(
                      "rounded-md px-3 py-2 text-sm transition-colors",
                      highlighted
                        ? "bg-primary/10 ring-1 ring-primary/30"
                        : "bg-transparent",
                    )}
                  >
                    <div className="mb-0.5 flex items-baseline gap-2">
                      <span className="font-medium">{turn.speaker}</span>
                      <span className="text-xs text-muted-foreground">
                        {turn.timestamp}
                      </span>
                    </div>
                    <p className="leading-relaxed text-foreground/90">{turn.text}</p>
                  </li>
                );
              })}
            </ol>
          )}
        </div>
      </SheetContent>
    </Sheet>
  );
}
