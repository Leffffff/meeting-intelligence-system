import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { render, screen } from "@testing-library/react";
import type { ReactNode } from "react";
import { MemoryRouter } from "react-router-dom";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";

import { ChatPage } from "@/pages/ChatPage";
import { InsightsPage } from "@/pages/InsightsPage";
import { MeetingsPage } from "@/pages/MeetingsPage";

function renderWithProviders(ui: ReactNode) {
  const queryClient = new QueryClient({
    defaultOptions: { queries: { retry: false } },
  });
  return render(
    <QueryClientProvider client={queryClient}>
      <MemoryRouter>{ui}</MemoryRouter>
    </QueryClientProvider>,
  );
}

describe("page smoke tests", () => {
  beforeEach(() => {
    // Stub the network so useMeetings resolves to an empty list.
    vi.stubGlobal(
      "fetch",
      vi.fn(() =>
        Promise.resolve({
          ok: true,
          status: 200,
          json: () => Promise.resolve([]),
        } as Response),
      ),
    );
  });

  afterEach(() => {
    vi.unstubAllGlobals();
  });

  it("renders the Meetings page heading and upload zone", () => {
    renderWithProviders(<MeetingsPage />);
    expect(
      screen.getByRole("heading", { name: "Meetings", level: 1 }),
    ).toBeInTheDocument();
    expect(
      screen.getByRole("button", { name: /upload transcript files/i }),
    ).toBeInTheDocument();
  });

  it("renders the Chat page heading", () => {
    renderWithProviders(<ChatPage />);
    expect(
      screen.getByRole("heading", { name: "Chat", level: 1 }),
    ).toBeInTheDocument();
  });

  it("renders the Insights page heading", () => {
    renderWithProviders(<InsightsPage />);
    expect(
      screen.getByRole("heading", { name: "Insights", level: 1 }),
    ).toBeInTheDocument();
  });
});
