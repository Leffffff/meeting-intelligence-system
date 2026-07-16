import type { Page } from "@playwright/test";

import {
  CHAT_ANSWER,
  CHAT_NOT_DISCUSSED,
  MEETINGS,
  OFF_TOPIC_QUESTION,
  TRANSCRIPTS,
} from "./data";

/**
 * Install deterministic routes for every /api/* call the frontend makes.
 * Interception happens in the browser, so no backend is required.
 */
export async function mockApi(page: Page): Promise<void> {
  await page.route(/\/api\/health$/, (route) =>
    route.fulfill({ json: { status: "ok" } }),
  );

  await page.route(/\/api\/meetings$/, (route) =>
    route.fulfill({ json: MEETINGS }),
  );

  await page.route(/\/api\/meetings\/[^/]+\/transcript$/, (route) => {
    const match = route.request().url().match(/\/meetings\/([^/]+)\/transcript/);
    const id = match?.[1] ?? "";
    const transcript = TRANSCRIPTS[id] ?? { meeting_id: id, turns: [] };
    return route.fulfill({ json: transcript });
  });

  await page.route(/\/api\/chat$/, (route) => {
    const body = route.request().postDataJSON() as { question?: string };
    const isOffTopic = (body.question ?? "").includes("vacation policy");
    return route.fulfill({ json: isOffTopic ? CHAT_NOT_DISCUSSED : CHAT_ANSWER });
  });
}

export { OFF_TOPIC_QUESTION };
