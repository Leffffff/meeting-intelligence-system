import type { Citation } from "@/api/chat";

/** A single message in the chat transcript (local UI state). */
export interface ChatMessage {
  id: string;
  role: "user" | "assistant";
  content: string;
  citations?: Citation[];
  status?: "pending" | "error";
}
