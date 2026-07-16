import { apiFetch } from "@/api/client";

/** A clickable citation. Mirrors `app.models.chat.Citation`. */
export interface Citation {
  meeting_id: string;
  meeting_title: string;
  timestamp: string;
  snippet: string;
  chunk_id: string;
}

export interface ChatResponse {
  answer: string;
  citations: Citation[];
}

export interface ChatRequest {
  question: string;
  meeting_id?: string | null;
}

/** POST /api/chat — answer a question with citations, optionally scoped to a meeting. */
export function postChat(request: ChatRequest): Promise<ChatResponse> {
  return apiFetch<ChatResponse>("/chat", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(request),
  });
}
