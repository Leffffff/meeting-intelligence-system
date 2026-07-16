import { CalendarClock, LayoutList, MessagesSquare, Sparkles } from "lucide-react";
import { NavLink, Outlet } from "react-router-dom";

import { cn } from "@/lib/utils";
import { useHealth } from "@/hooks/useHealth";

const NAV_ITEMS = [
  { to: "/meetings", label: "Meetings", icon: LayoutList },
  { to: "/chat", label: "Chat", icon: MessagesSquare },
  { to: "/insights", label: "Insights", icon: Sparkles },
] as const;

/** Application chrome: fixed sidebar navigation plus the routed page outlet. */
export function AppShell() {
  const { isSuccess, isError } = useHealth();
  const status = isSuccess ? "online" : isError ? "offline" : "connecting";

  return (
    <div className="flex min-h-screen bg-background text-foreground">
      <aside className="flex w-60 shrink-0 flex-col border-r bg-card/40 px-4 py-6">
        <div className="mb-8 flex items-center gap-2 px-2">
          <CalendarClock className="size-6 text-primary" />
          <span className="text-base font-semibold tracking-tight">
            Meeting Intel
          </span>
        </div>

        <nav className="flex flex-col gap-1">
          {NAV_ITEMS.map(({ to, label, icon: Icon }) => (
            <NavLink
              key={to}
              to={to}
              className={({ isActive }) =>
                cn(
                  "flex items-center gap-3 rounded-md px-3 py-2 text-sm font-medium transition-colors",
                  isActive
                    ? "bg-primary/10 text-primary"
                    : "text-muted-foreground hover:bg-accent hover:text-foreground",
                )
              }
            >
              <Icon className="size-4" />
              {label}
            </NavLink>
          ))}
        </nav>

        <div className="mt-auto flex items-center gap-2 px-3 text-xs text-muted-foreground">
          <span
            className={cn(
              "size-2 rounded-full",
              status === "online" && "bg-emerald-500",
              status === "offline" && "bg-destructive",
              status === "connecting" && "bg-amber-500",
            )}
            aria-hidden
          />
          <span>API {status}</span>
        </div>
      </aside>

      <main className="flex-1 overflow-y-auto">
        <div className="mx-auto max-w-5xl px-8 py-10">
          <Outlet />
        </div>
      </main>
    </div>
  );
}
