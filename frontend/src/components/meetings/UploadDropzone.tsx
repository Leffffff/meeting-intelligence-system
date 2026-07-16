import { Loader2, UploadCloud } from "lucide-react";
import { useCallback, useRef, useState } from "react";
import { toast } from "sonner";

import { useUploadMeetings } from "@/hooks/useMeetings";
import { cn } from "@/lib/utils";

/** Drag-and-drop (and click-to-browse) zone that uploads transcript files. */
export function UploadDropzone() {
  const [isDragging, setIsDragging] = useState(false);
  const inputRef = useRef<HTMLInputElement>(null);
  const upload = useUploadMeetings();

  const handleFiles = useCallback(
    (fileList: FileList | null) => {
      if (!fileList || fileList.length === 0) return;
      const files = Array.from(fileList);
      upload.mutate(files, {
        onSuccess: (meetings) =>
          toast.success(
            `Ingested ${meetings.length} transcript${meetings.length === 1 ? "" : "s"}.`,
          ),
        onError: (error) => toast.error(error.message),
      });
    },
    [upload],
  );

  return (
    <div
      role="button"
      tabIndex={0}
      aria-label="Upload transcript files"
      onClick={() => inputRef.current?.click()}
      onKeyDown={(e) => {
        if (e.key === "Enter" || e.key === " ") inputRef.current?.click();
      }}
      onDragOver={(e) => {
        e.preventDefault();
        setIsDragging(true);
      }}
      onDragLeave={() => setIsDragging(false)}
      onDrop={(e) => {
        e.preventDefault();
        setIsDragging(false);
        handleFiles(e.dataTransfer.files);
      }}
      className={cn(
        "flex cursor-pointer flex-col items-center justify-center rounded-lg border border-dashed px-6 py-10 text-center transition-colors",
        isDragging
          ? "border-primary bg-primary/5"
          : "border-border hover:border-primary/60 hover:bg-accent/40",
        upload.isPending && "pointer-events-none opacity-70",
      )}
    >
      <input
        ref={inputRef}
        type="file"
        accept=".txt,.md,.vtt,text/plain"
        multiple
        hidden
        onChange={(e) => handleFiles(e.target.files)}
      />
      {upload.isPending ? (
        <Loader2 className="mb-3 size-6 animate-spin text-primary" />
      ) : (
        <UploadCloud className="mb-3 size-6 text-primary" />
      )}
      <p className="text-sm font-medium">
        {upload.isPending
          ? "Ingesting transcripts…"
          : "Drag & drop transcripts, or click to browse"}
      </p>
      <p className="mt-1 text-xs text-muted-foreground">
        Plain-text transcripts with speaker labels and timestamps · up to 5&nbsp;MB each
      </p>
    </div>
  );
}
