import { MessagesSquare } from "lucide-react";

import { ChatPanel } from "@/components/chat/ChatPanel";
import { EmptyState } from "@/components/layout/EmptyState";
import { ErrorState } from "@/components/layout/ErrorState";
import { PageHeader } from "@/components/layout/PageHeader";
import { Skeleton } from "@/components/ui/skeleton";
import { useMeetings } from "@/hooks/useMeetings";

/** Chat page: conversation UI with scope selector and a transcript citation panel. */
export function ChatPage() {
  const { data: meetings, isLoading, isError, error, refetch } = useMeetings();

  return (
    <div>
      <PageHeader
        title="Chat"
        description="Ask questions about your meetings and get answers with cited sources."
      />

      {isLoading ? (
        <Skeleton className="h-[60vh] w-full" />
      ) : isError ? (
        <ErrorState
          title="Couldn't load meetings"
          message={error instanceof Error ? error.message : "Unknown error"}
          onRetry={() => void refetch()}
        />
      ) : meetings && meetings.length > 0 ? (
        <ChatPanel meetings={meetings} />
      ) : (
        <EmptyState
          icon={MessagesSquare}
          title="No meetings to chat about yet"
          description="Upload a transcript on the Meetings page first, then come back to ask questions."
        />
      )}
    </div>
  );
}
