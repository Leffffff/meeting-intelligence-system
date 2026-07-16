import { useMutation } from "@tanstack/react-query";

import { postChat, type ChatRequest, type ChatResponse } from "@/api/chat";

/** Send a chat question and receive an answer with citations. */
export function useChat() {
  return useMutation<ChatResponse, Error, ChatRequest>({ mutationFn: postChat });
}
