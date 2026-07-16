import ReactMarkdown from "react-markdown";
import type { Components } from "react-markdown";

/**
 * Strip inline citation markers like "[incident retro @ 00:01:22]" from the prose.
 * Why: the clickable citation chips rendered below the answer already carry the
 * same source + timestamp, so leaving the markers inline is redundant noise.
 */
function stripCitationMarkers(text: string): string {
  return text.replace(/\s*\[[^\]]*@\s*\d{1,2}:\d{2}(?::\d{2})?\]/g, "");
}

// Map markdown nodes to Tailwind-styled elements sized for the chat bubble.
// react-markdown renders no raw HTML by default, so this is XSS-safe.
const components: Components = {
  p: ({ children }) => <p className="mb-2 leading-relaxed last:mb-0">{children}</p>,
  ul: ({ children }) => (
    <ul className="mb-2 list-disc space-y-1 pl-5 last:mb-0">{children}</ul>
  ),
  ol: ({ children }) => (
    <ol className="mb-2 list-decimal space-y-1 pl-5 last:mb-0">{children}</ol>
  ),
  li: ({ children }) => <li className="leading-relaxed">{children}</li>,
  strong: ({ children }) => <strong className="font-semibold">{children}</strong>,
  em: ({ children }) => <em className="italic">{children}</em>,
  code: ({ children }) => (
    <code className="rounded bg-muted px-1 py-0.5 font-mono text-xs">{children}</code>
  ),
  // The model occasionally emits headings; keep them inline-weight, not huge.
  h1: ({ children }) => <p className="mb-2 font-semibold last:mb-0">{children}</p>,
  h2: ({ children }) => <p className="mb-2 font-semibold last:mb-0">{children}</p>,
  h3: ({ children }) => <p className="mb-2 font-semibold last:mb-0">{children}</p>,
};

/** Renders an assistant answer's markdown (bold, lists, etc.) inside a chat bubble. */
export function AssistantMarkdown({ content }: { content: string }) {
  return (
    <div className="text-sm">
      <ReactMarkdown components={components}>
        {stripCitationMarkers(content)}
      </ReactMarkdown>
    </div>
  );
}
