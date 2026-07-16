import { apiFetch } from "@/api/client";

/** A task extracted from a meeting. Mirrors `app.models.insights.ActionItem`. */
export interface ActionItem {
  task: string;
  owner: string | null;
  due: string | null;
}

/** Structured insights for a meeting. Mirrors `app.models.insights.Insights`. */
export interface Insights {
  decisions: string[];
  action_items: ActionItem[];
  key_topics: string[];
}

/** Meeting summary as returned by the backend. Mirrors `app.models.meeting.Meeting`. */
export interface Meeting {
  id: string;
  title: string;
  date: string; // ISO date (YYYY-MM-DD)
  filename: string;
  participants: string[];
  duration_seconds: number;
  chunk_count: number;
  created_at: string; // ISO datetime
  insights: Insights | null;
}

/** GET /api/meetings — list ingested meetings, newest first. */
export function listMeetings(): Promise<Meeting[]> {
  return apiFetch<Meeting[]>("/meetings");
}

/** GET /api/meetings/{id} — single meeting incl. insights. */
export function getMeeting(id: string): Promise<Meeting> {
  return apiFetch<Meeting>(`/meetings/${id}`);
}

/** POST /api/meetings — multipart upload of one or more transcript files. */
export function uploadMeetings(files: File[]): Promise<Meeting[]> {
  const form = new FormData();
  for (const file of files) form.append("files", file);
  return apiFetch<Meeting[]>("/meetings", { method: "POST", body: form });
}

/** DELETE /api/meetings/{id}. */
export async function deleteMeeting(id: string): Promise<void> {
  await apiFetch<void>(`/meetings/${id}`, { method: "DELETE" });
}
