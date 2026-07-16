import { useState } from "react";

import type { ActionItem } from "@/api/meetings";
import { Checkbox } from "@/components/ui/checkbox";
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from "@/components/ui/table";
import { cn } from "@/lib/utils";

interface ActionItemsTableProps {
  items: ActionItem[];
}

/** Checklist-style table of action items with owners and optional due dates.
 * The checked state is a local UI convenience (progress tracking), not persisted. */
export function ActionItemsTable({ items }: ActionItemsTableProps) {
  const [done, setDone] = useState<Set<number>>(new Set());

  const toggle = (index: number) =>
    setDone((prev) => {
      const next = new Set(prev);
      if (next.has(index)) next.delete(index);
      else next.add(index);
      return next;
    });

  return (
    <Table>
      <TableHeader>
        <TableRow>
          <TableHead className="w-10" />
          <TableHead>Task</TableHead>
          <TableHead className="w-32">Owner</TableHead>
          <TableHead className="w-32">Due</TableHead>
        </TableRow>
      </TableHeader>
      <TableBody>
        {items.map((item, index) => {
          const checked = done.has(index);
          return (
            <TableRow key={index}>
              <TableCell>
                <Checkbox
                  checked={checked}
                  onCheckedChange={() => toggle(index)}
                  aria-label={`Mark "${item.task}" done`}
                />
              </TableCell>
              <TableCell
                className={cn(checked && "text-muted-foreground line-through")}
              >
                {item.task}
              </TableCell>
              <TableCell className="text-muted-foreground">
                {item.owner ?? "—"}
              </TableCell>
              <TableCell className="text-muted-foreground">
                {item.due ?? "—"}
              </TableCell>
            </TableRow>
          );
        })}
      </TableBody>
    </Table>
  );
}
