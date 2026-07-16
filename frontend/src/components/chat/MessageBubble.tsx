import type { Citation } from "@/api/chat";
import { AssistantMarkdown } from "@/components/chat/AssistantMarkdown";
import { CitationChip } from "@/components/chat/CitationChip";
import type { ChatMessage } from "@/components/chat/types";
import { cn } from "@/lib/utils";

interface MessageBubbleProps {
  message: ChatMessage;
  onCitationClick: (citation: Citation) => void;
}

/** Renders one user or assistant message, with citation chips and pending/error states. */
export function MessageBubble({ message, onCitationClick }: MessageBubbleProps) {
  const isUser = message.role === "user";

  return (
    <div className={cn("flex", isUser ? "justify-end" : "justify-start")}>
      <div
        className={cn(
          "max-w-[80%] rounded-lg px-4 py-2.5 text-sm",
          isUser
            ? "bg-primary text-primary-foreground"
            : "border bg-card text-card-foreground",
          message.status === "error" && "border-destructive/40 bg-destructive/5",
        )}
      >
        {message.status === "pending" ? (
          <span className="flex gap-1 py-1" aria-label="Thinking">
            <span className="size-1.5 animate-bounce rounded-full bg-muted-foreground [animation-delay:-0.3s]" />
            <span className="size-1.5 animate-bounce rounded-full bg-muted-foreground [animation-delay:-0.15s]" />
            <span className="size-1.5 animate-bounce rounded-full bg-muted-foreground" />
          </span>
        ) : isUser ? (
          <p className="whitespace-pre-wrap leading-relaxed">{message.content}</p>
        ) : (
          <AssistantMarkdown content={message.content} />
        )}

        {message.citations && message.citations.length > 0 ? (
          <div className="mt-3 flex flex-wrap gap-1.5">
            {message.citations.map((citation) => (
              <CitationChip
                key={`${citation.chunk_id}-${citation.timestamp}`}
                citation={citation}
                onClick={onCitationClick}
              />
            ))}
          </div>
        ) : null}
      </div>
    </div>
  );
}
