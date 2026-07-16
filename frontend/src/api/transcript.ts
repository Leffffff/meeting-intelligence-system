import { apiFetch } from "@/api/client";

export interface TranscriptTurn {
  speaker: string;
  timestamp: string;
  seconds: number;
  text: string;
}

export interface TranscriptResponse {
  meeting_id: string;
  turns: TranscriptTurn[];
}

/** GET /api/meetings/{id}/transcript — full ordered transcript for the citation panel. */
export function getTranscript(meetingId: string): Promise<TranscriptResponse> {
  return apiFetch<TranscriptResponse>(`/meetings/${meetingId}/transcript`);
}
