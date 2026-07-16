import { useQuery } from "@tanstack/react-query";

import { getTranscript } from "@/api/transcript";

/** Load a meeting transcript; only fetches when a meetingId is provided. */
export function useTranscript(meetingId: string | null) {
  return useQuery({
    queryKey: ["transcript", meetingId],
    queryFn: () => getTranscript(meetingId as string),
    enabled: Boolean(meetingId),
    staleTime: 5 * 60_000,
  });
}
