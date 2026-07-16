import { Loader2, Sparkles } from "lucide-react";
import { toast } from "sonner";

import { Button } from "@/components/ui/button";
import { useUploadMeetings } from "@/hooks/useMeetings";
import { sampleFiles } from "@/samples";

/** Ingests the three bundled sample transcripts so the app is explorable immediately. */
export function LoadSamplesButton() {
  const upload = useUploadMeetings();

  return (
    <Button
      variant="outline"
      disabled={upload.isPending}
      onClick={() =>
        upload.mutate(sampleFiles(), {
          onSuccess: (meetings) =>
            toast.success(`Loaded ${meetings.length} sample transcripts.`),
          onError: (error) => toast.error(error.message),
        })
      }
    >
      {upload.isPending ? (
        <Loader2 className="size-4 animate-spin" />
      ) : (
        <Sparkles className="size-4" />
      )}
      Load sample transcripts
    </Button>
  );
}
