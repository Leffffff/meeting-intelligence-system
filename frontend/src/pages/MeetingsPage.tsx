import { FileText } from "lucide-react";

import { EmptyState } from "@/components/layout/EmptyState";
import { ErrorState } from "@/components/layout/ErrorState";
import { PageHeader } from "@/components/layout/PageHeader";
import { LoadSamplesButton } from "@/components/meetings/LoadSamplesButton";
import { MeetingCard } from "@/components/meetings/MeetingCard";
import { MeetingListSkeleton } from "@/components/meetings/MeetingListSkeleton";
import { UploadDropzone } from "@/components/meetings/UploadDropzone";
import { useMeetings } from "@/hooks/useMeetings";

/** Meetings page: upload zone plus the list of ingested meetings. */
export function MeetingsPage() {
  const { data: meetings, isLoading, isError, error, refetch } = useMeetings();

  return (
    <div className="space-y-8">
      <PageHeader
        title="Meetings"
        description="Upload transcripts, then browse participants, dates, and durations."
      />

      <UploadDropzone />

      <section className="space-y-3">
        {isLoading ? (
          <MeetingListSkeleton />
        ) : isError ? (
          <ErrorState
            title="Couldn't load meetings"
            message={error instanceof Error ? error.message : "Unknown error"}
            onRetry={() => void refetch()}
          />
        ) : meetings && meetings.length > 0 ? (
          meetings.map((meeting) => (
            <MeetingCard key={meeting.id} meeting={meeting} />
          ))
        ) : (
          <EmptyState
            icon={FileText}
            title="No meetings yet"
            description="Upload a transcript above, or load a few realistic samples to explore the app."
            action={<LoadSamplesButton />}
          />
        )}
      </section>
    </div>
  );
}
