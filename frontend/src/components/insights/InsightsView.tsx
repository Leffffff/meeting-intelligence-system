import { CheckSquare, Lightbulb, Tag } from "lucide-react";

import type { Meeting } from "@/api/meetings";
import { ActionItemsTable } from "@/components/insights/ActionItemsTable";
import { Badge } from "@/components/ui/badge";
import {
  Card,
  CardContent,
  CardHeader,
  CardTitle,
} from "@/components/ui/card";
import type { LucideIcon } from "lucide-react";
import type { ReactNode } from "react";

function Section({
  icon: Icon,
  title,
  count,
  children,
}: {
  icon: LucideIcon;
  title: string;
  count: number;
  children: ReactNode;
}) {
  return (
    <Card>
      <CardHeader className="pb-3">
        <CardTitle className="flex items-center gap-2 text-sm">
          <Icon className="size-4 text-primary" />
          {title}
          <span className="text-xs font-normal text-muted-foreground">
            ({count})
          </span>
        </CardTitle>
      </CardHeader>
      <CardContent>
        {count === 0 ? (
          <p className="text-sm text-muted-foreground">None extracted.</p>
        ) : (
          children
        )}
      </CardContent>
    </Card>
  );
}

interface InsightsViewProps {
  meeting: Meeting;
}

/** Renders a meeting's decisions, action items, and key topics. */
export function InsightsView({ meeting }: InsightsViewProps) {
  const insights = meeting.insights ?? {
    decisions: [],
    action_items: [],
    key_topics: [],
  };

  return (
    <div className="space-y-4">
      <Section
        icon={Lightbulb}
        title="Decisions"
        count={insights.decisions.length}
      >
        <ul className="list-inside list-disc space-y-1.5 text-sm">
          {insights.decisions.map((decision, i) => (
            <li key={i}>{decision}</li>
          ))}
        </ul>
      </Section>

      <Section
        icon={CheckSquare}
        title="Action Items"
        count={insights.action_items.length}
      >
        <ActionItemsTable items={insights.action_items} />
      </Section>

      <Section icon={Tag} title="Key Topics" count={insights.key_topics.length}>
        <div className="flex flex-wrap gap-1.5">
          {insights.key_topics.map((topic, i) => (
            <Badge key={i} variant="secondary">
              {topic}
            </Badge>
          ))}
        </div>
      </Section>
    </div>
  );
}
