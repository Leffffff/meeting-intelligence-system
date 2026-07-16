import type { Meeting } from "@/api/meetings";
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select";

export const ALL_MEETINGS = "all";

interface ScopeSelectorProps {
  meetings: Meeting[];
  value: string;
  onChange: (value: string) => void;
}

/** Chooses whether questions are answered across all meetings or one specific meeting. */
export function ScopeSelector({ meetings, value, onChange }: ScopeSelectorProps) {
  return (
    <div className="flex items-center gap-2">
      <span className="text-xs font-medium text-muted-foreground">Scope</span>
      <Select value={value} onValueChange={onChange}>
        <SelectTrigger className="w-56">
          <SelectValue />
        </SelectTrigger>
        <SelectContent>
          <SelectItem value={ALL_MEETINGS}>All meetings</SelectItem>
          {meetings.map((meeting) => (
            <SelectItem key={meeting.id} value={meeting.id}>
              {meeting.title}
            </SelectItem>
          ))}
        </SelectContent>
      </Select>
    </div>
  );
}
