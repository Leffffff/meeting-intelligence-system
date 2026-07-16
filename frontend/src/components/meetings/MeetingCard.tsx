import { Clock, Trash2, Users } from "lucide-react";
import { toast } from "sonner";

import type { Meeting } from "@/api/meetings";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent } from "@/components/ui/card";
import { useDeleteMeeting } from "@/hooks/useMeetings";
import { formatDate, formatDuration } from "@/lib/format";

interface MeetingCardProps {
  meeting: Meeting;
}

/** A single meeting row: title, date, duration, participants, and a delete action. */
export function MeetingCard({ meeting }: MeetingCardProps) {
  const remove = useDeleteMeeting();

  return (
    <Card>
      <CardContent className="flex items-start justify-between gap-4 p-5">
        <div className="min-w-0 space-y-2">
          <div className="flex items-center gap-3">
            <h3 className="truncate text-base font-semibold">{meeting.title}</h3>
            <span className="text-xs text-muted-foreground">
              {formatDate(meeting.date)}
            </span>
          </div>

          <div className="flex flex-wrap items-center gap-x-4 gap-y-1 text-xs text-muted-foreground">
            <span className="inline-flex items-center gap-1">
              <Clock className="size-3.5" />
              {formatDuration(meeting.duration_seconds)}
            </span>
            <span className="inline-flex items-center gap-1">
              <Users className="size-3.5" />
              {meeting.participants.length} participants
            </span>
            <span>{meeting.chunk_count} chunks</span>
          </div>

          <div className="flex flex-wrap gap-1.5 pt-1">
            {meeting.participants.map((name) => (
              <Badge key={name} variant="secondary">
                {name}
              </Badge>
            ))}
          </div>
        </div>

        <Button
          variant="ghost"
          size="icon"
          aria-label={`Delete ${meeting.title}`}
          disabled={remove.isPending}
          onClick={() =>
            remove.mutate(meeting.id, {
              onSuccess: () => toast.success("Meeting deleted."),
              onError: (error) => toast.error(error.message),
            })
          }
        >
          <Trash2 className="size-4" />
        </Button>
      </CardContent>
    </Card>
  );
}
