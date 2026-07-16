import { Sparkles } from "lucide-react";
import { useState } from "react";

import { InsightsView } from "@/components/insights/InsightsView";
import { EmptyState } from "@/components/layout/EmptyState";
import { ErrorState } from "@/components/layout/ErrorState";
import { PageHeader } from "@/components/layout/PageHeader";
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select";
import { Skeleton } from "@/components/ui/skeleton";
import { useMeetings } from "@/hooks/useMeetings";

/** Insights page: decisions, action items, and key topics for a selected meeting. */
export function InsightsPage() {
  const { data: meetings, isLoading, isError, error, refetch } = useMeetings();
  const [selectedId, setSelectedId] = useState<string | null>(null);

  const selected =
    meetings?.find((m) => m.id === selectedId) ?? meetings?.[0] ?? null;

  return (
    <div className="space-y-6">
      <PageHeader
        title="Insights"
        description="Decisions, action items, and key topics extracted from each meeting."
      />

      {isLoading ? (
        <div className="space-y-4">
          <Skeleton className="h-9 w-64" />
          <Skeleton className="h-40 w-full" />
        </div>
      ) : isError ? (
        <ErrorState
          title="Couldn't load insights"
          message={error instanceof Error ? error.message : "Unknown error"}
          onRetry={() => void refetch()}
        />
      ) : meetings && meetings.length > 0 && selected ? (
        <>
          <div className="flex items-center gap-2">
            <span className="text-xs font-medium text-muted-foreground">
              Meeting
            </span>
            <Select
              value={selected.id}
              onValueChange={(value) => setSelectedId(value)}
            >
              <SelectTrigger className="w-64">
                <SelectValue />
              </SelectTrigger>
              <SelectContent>
                {meetings.map((meeting) => (
                  <SelectItem key={meeting.id} value={meeting.id}>
                    {meeting.title}
                  </SelectItem>
                ))}
              </SelectContent>
            </Select>
          </div>
          <InsightsView meeting={selected} />
        </>
      ) : (
        <EmptyState
          icon={Sparkles}
          title="No insights yet"
          description="Upload a transcript on the Meetings page — insights are extracted automatically during ingestion."
        />
      )}
    </div>
  );
}
