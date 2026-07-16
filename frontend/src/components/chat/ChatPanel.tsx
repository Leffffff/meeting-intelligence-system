import { SendHorizontal } from "lucide-react";
import { useEffect, useRef, useState } from "react";
import { toast } from "sonner";

import type { Citation } from "@/api/chat";
import type { Meeting } from "@/api/meetings";
import { CitationSheet } from "@/components/chat/CitationSheet";
import { MessageBubble } from "@/components/chat/MessageBubble";
import { ALL_MEETINGS, ScopeSelector } from "@/components/chat/ScopeSelector";
import type { ChatMessage } from "@/components/chat/types";
import { Button } from "@/components/ui/button";
import { Textarea } from "@/components/ui/textarea";
import { useChat } from "@/hooks/useChat";

interface ChatPanelProps {
  meetings: Meeting[];
}

/** The full chat experience: scope selector, conversation, input, and citation panel. */
export function ChatPanel({ meetings }: ChatPanelProps) {
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [input, setInput] = useState("");
  const [scope, setScope] = useState<string>(ALL_MEETINGS);
  const [openCitation, setOpenCitation] = useState<Citation | null>(null);
  const chat = useChat();
  const bottomRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages]);

  const updateMessage = (id: string, patch: Partial<ChatMessage>) =>
    setMessages((prev) => prev.map((m) => (m.id === id ? { ...m, ...patch } : m)));

  const send = () => {
    const question = input.trim();
    if (!question || chat.isPending) return;

    const assistantId = crypto.randomUUID();
    setMessages((prev) => [
      ...prev,
      { id: crypto.randomUUID(), role: "user", content: question },
      { id: assistantId, role: "assistant", content: "", status: "pending" },
    ]);
    setInput("");

    chat.mutate(
      { question, meeting_id: scope === ALL_MEETINGS ? null : scope },
      {
        onSuccess: (res) =>
          updateMessage(assistantId, {
            content: res.answer,
            citations: res.citations,
            status: undefined,
          }),
        onError: (err) => {
          updateMessage(assistantId, { content: err.message, status: "error" });
          toast.error(err.message);
        },
      },
    );
  };

  return (
    <div className="flex h-[calc(100vh-13rem)] flex-col gap-4">
      <ScopeSelector meetings={meetings} value={scope} onChange={setScope} />

      <div className="flex-1 space-y-4 overflow-y-auto rounded-lg border bg-card/30 p-4">
        {messages.length === 0 ? (
          <div className="flex h-full items-center justify-center text-center text-sm text-muted-foreground">
            Ask a question about your meetings — e.g. "What decisions were made?"
          </div>
        ) : (
          messages.map((message) => (
            <MessageBubble
              key={message.id}
              message={message}
              onCitationClick={setOpenCitation}
            />
          ))
        )}
        <div ref={bottomRef} />
      </div>

      <div className="flex items-end gap-2">
        <Textarea
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onKeyDown={(e) => {
            if (e.key === "Enter" && !e.shiftKey) {
              e.preventDefault();
              send();
            }
          }}
          placeholder="Ask about discussions, decisions, or action items…"
          rows={1}
          className="resize-none"
        />
        <Button
          onClick={send}
          disabled={!input.trim() || chat.isPending}
          size="icon"
          aria-label="Send"
        >
          <SendHorizontal className="size-4" />
        </Button>
      </div>

      <CitationSheet citation={openCitation} onClose={() => setOpenCitation(null)} />
    </div>
  );
}
