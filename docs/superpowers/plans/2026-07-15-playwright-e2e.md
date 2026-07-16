# Playwright E2E Suite Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Add a headless, CI-runnable Playwright E2E suite for the frontend with a deterministic mocked project (default gate) and an opt-in live project against the real stack.

**Architecture:** One `playwright.config.ts` defines two projects. The `mocked` project intercepts every `/api/*` call with fixed JSON fixtures via `page.route()`, so it needs no backend and no API keys. The `live` project runs only `live.smoke.spec.ts` against the already-running docker stack on `:5173` with loose assertions. Because the app already exists, each spec is expected to PASS on first correct run (E2E characterization, not red-green TDD) — a failure means the selector or fixture is wrong, not that a feature is missing.

**Tech Stack:** `@playwright/test`, TypeScript, Vite dev server (`webServer` with `reuseExistingServer`).

## Global Constraints

- Frontend calls these endpoints (base `/api`): `GET /health`, `GET /meetings`, `GET /meetings/{id}/transcript`, `POST /chat`. Match these shapes verbatim.
- Type shapes (from `src/api/*`): `Meeting { id, title, date, filename, participants[], duration_seconds, chunk_count, created_at, insights: Insights | null }`; `Insights { decisions: string[], action_items: {task, owner, due}[], key_topics: string[] }`; `ChatResponse { answer: string, citations: Citation[] }`; `Citation { meeting_id, meeting_title, timestamp, snippet, chunk_id }`; `TranscriptResponse { meeting_id, turns: {speaker, timestamp, seconds, text}[] }`.
- Never assert exact LLM wording in the live project.
- React 18 / Vite 5 / TS strict are already pinned — do not bump them.
- No new runtime dependencies; Playwright is `devDependencies` only.
- Prefer `getByRole` locators over CSS selectors.

---

### Task 1: Playwright harness + fixtures + meetings spec

**Files:**
- Modify: `frontend/package.json` (add devDep + scripts)
- Create: `frontend/playwright.config.ts`
- Create: `frontend/e2e/fixtures/data.ts`
- Create: `frontend/e2e/fixtures/api.ts`
- Create: `frontend/e2e/meetings.spec.ts`
- Modify: `frontend/.gitignore` (ignore Playwright artifacts)

**Interfaces:**
- Produces:
  - `data.ts` exports `MEETINGS: Meeting[]`, `TRANSCRIPTS: Record<string, TranscriptResponse>`, `CHAT_ANSWER: ChatResponse`, `CHAT_NOT_DISCUSSED: ChatResponse`, `OFF_TOPIC_QUESTION: string`.
  - `api.ts` exports `async function mockApi(page: Page): Promise<void>` which installs all `/api/*` routes.
- Consumes: nothing (first task).

- [ ] **Step 1: Install Playwright and browsers**

Run from `frontend/`:
```bash
npm install -D @playwright/test@^1.48.0
npx playwright install chromium
```
Expected: `@playwright/test` appears in `devDependencies`; Chromium downloads.

- [ ] **Step 2: Add npm scripts**

In `frontend/package.json`, add to `"scripts"`:
```json
"test:e2e": "playwright test --project=mocked",
"test:e2e:live": "playwright test --project=live",
"test:e2e:ui": "playwright test --project=mocked --ui"
```

- [ ] **Step 3: Ignore Playwright artifacts**

Append to `frontend/.gitignore` (create the file if missing):
```
/test-results/
/playwright-report/
/blob-report/
/playwright/.cache/
```

- [ ] **Step 4: Write the Playwright config**

Create `frontend/playwright.config.ts`:
```ts
import { defineConfig, devices } from "@playwright/test";

const PORT = 5173;
const BASE_URL = `http://localhost:${PORT}`;

export default defineConfig({
  testDir: "./e2e",
  fullyParallel: true,
  forbidOnly: !!process.env.CI,
  retries: process.env.CI ? 1 : 0,
  reporter: process.env.CI ? "list" : [["list"], ["html", { open: "never" }]],
  use: {
    baseURL: BASE_URL,
    trace: "on-first-retry",
  },
  projects: [
    {
      name: "mocked",
      testIgnore: "**/live.smoke.spec.ts",
      use: { ...devices["Desktop Chrome"] },
    },
    {
      name: "live",
      testMatch: "**/live.smoke.spec.ts",
      use: { ...devices["Desktop Chrome"] },
    },
  ],
  webServer: {
    command: "npm run dev",
    url: BASE_URL,
    reuseExistingServer: !process.env.CI,
    timeout: 120_000,
  },
});
```

- [ ] **Step 5: Write the fixture data**

Create `frontend/e2e/fixtures/data.ts`:
```ts
import type { Citation } from "@/api/chat";
import type { Meeting } from "@/api/meetings";
import type { TranscriptResponse } from "@/api/transcript";

export const OFF_TOPIC_QUESTION = "What is the company's vacation policy?";

const teamStandup: Meeting = {
  id: "team-standup",
  title: "team standup",
  date: "2026-07-15",
  filename: "team-standup.txt",
  participants: ["Priya", "Dev", "Marco", "Sofia"],
  duration_seconds: 105,
  chunk_count: 1,
  created_at: "2026-07-15T15:03:32.538847Z",
  insights: {
    decisions: [
      "The analytics dashboard is being pushed to the next sprint to focus on checkout.",
      "A mid-sprint demo will be held on Wednesday afternoon.",
    ],
    action_items: [
      { task: "Wire up new error states for the checkout refactor", owner: "Dev", due: null },
      { task: "Send updated Stripe test keys to Dev", owner: "Marco", due: "End of day" },
    ],
    key_topics: ["Checkout refactor progress", "Mid-sprint demo planning"],
  },
};

const incidentRetro: Meeting = {
  id: "incident-retro",
  title: "incident retro",
  date: "2026-07-15",
  filename: "incident-retro.txt",
  participants: ["Lena", "Raj", "Tom"],
  duration_seconds: 128,
  chunk_count: 1,
  created_at: "2026-07-15T15:04:10.000000Z",
  insights: {
    decisions: ["Config changes to production now require a second reviewer."],
    action_items: [
      { task: "Update the deploy pipeline to enforce two approvals", owner: "Tom", due: null },
    ],
    key_topics: ["Slow alerting", "Unguarded config changes"],
  },
};

export const MEETINGS: Meeting[] = [teamStandup, incidentRetro];

export const TRANSCRIPTS: Record<string, TranscriptResponse> = {
  "incident-retro": {
    meeting_id: "incident-retro",
    turns: [
      { speaker: "Lena", timestamp: "00:00:02", seconds: 2, text: "Welcome to the retro for yesterday's API outage." },
      { speaker: "Lena", timestamp: "00:01:10", seconds: 70, text: "First decision: config changes to production now require a second reviewer." },
      { speaker: "Tom", timestamp: "00:01:22", seconds: 82, text: "Agreed. I'll update the deploy pipeline to enforce two approvals on prod config changes." },
      { speaker: "Raj", timestamp: "00:01:41", seconds: 101, text: "Yes, I'll add a crash-loop alert with no averaging window by end of week." },
    ],
  },
};

const citations: Citation[] = [
  {
    meeting_id: "incident-retro",
    meeting_title: "incident retro",
    timestamp: "00:01:22",
    snippet: "I'll update the deploy pipeline to enforce two approvals on prod config changes.",
    chunk_id: "incident-retro-0",
  },
  {
    meeting_id: "incident-retro",
    meeting_title: "incident retro",
    timestamp: "00:01:41",
    snippet: "I'll add a crash-loop alert with no averaging window by end of week.",
    chunk_id: "incident-retro-0",
  },
];

export const CHAT_ANSWER: ChatResponseShape = {
  answer:
    "Two action items came out of the incident retro: Tom will enforce two approvals on prod config changes [incident retro @ 00:01:22], and Raj will add a crash-loop alert [incident retro @ 00:01:41].",
  citations,
};

export const CHAT_NOT_DISCUSSED: ChatResponseShape = {
  answer: "That topic was not discussed in any of the provided meeting transcripts.",
  citations: [],
};

// Local alias to avoid importing the interface name twice.
type ChatResponseShape = { answer: string; citations: Citation[] };
```

- [ ] **Step 6: Write the mock-API helper**

Create `frontend/e2e/fixtures/api.ts`:
```ts
import type { Page } from "@playwright/test";

import {
  CHAT_ANSWER,
  CHAT_NOT_DISCUSSED,
  MEETINGS,
  OFF_TOPIC_QUESTION,
  TRANSCRIPTS,
} from "./data";

/** Install deterministic routes for every /api/* call the frontend makes. */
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
```

- [ ] **Step 7: Write the meetings spec**

Create `frontend/e2e/meetings.spec.ts`:
```ts
import { expect, test } from "@playwright/test";

import { mockApi } from "./fixtures/api";

test.beforeEach(async ({ page }) => {
  await mockApi(page);
});

test("meetings page lists seeded meetings", async ({ page }) => {
  await page.goto("/meetings");

  await expect(page.getByRole("heading", { name: "Meetings", level: 1 })).toBeVisible();
  await expect(page.getByRole("heading", { name: "team standup" })).toBeVisible();
  await expect(page.getByRole("heading", { name: "incident retro" })).toBeVisible();

  // participant chips + API-online badge
  await expect(page.getByText("Priya")).toBeVisible();
  await expect(page.getByText("online")).toBeVisible();
});
```

- [ ] **Step 8: Run the mocked suite**

Run: `npm run test:e2e`
Expected: 1 passed (meetings.spec.ts). If it fails on a locator, fix the selector to match the rendered DOM; if it fails on network, confirm the route regex matches `/api/...`.

- [ ] **Step 9: Commit** (only if the user has authorized commits)

```bash
git add frontend/package.json frontend/package-lock.json frontend/playwright.config.ts frontend/.gitignore frontend/e2e
git commit -m "test: add Playwright harness, fixtures, and meetings E2E"
```

---

### Task 2: Chat spec — answer, citations, transcript panel

**Files:**
- Create: `frontend/e2e/chat.spec.ts`

**Interfaces:**
- Consumes: `mockApi` from `./fixtures/api`; `CHAT_ANSWER` citations reference `incident retro @ 00:01:22`.
- Produces: nothing downstream.

- [ ] **Step 1: Write the chat spec**

Create `frontend/e2e/chat.spec.ts`:
```ts
import { expect, test } from "@playwright/test";

import { mockApi } from "./fixtures/api";

test.beforeEach(async ({ page }) => {
  await mockApi(page);
  await page.goto("/chat");
});

test("chat returns an answer with inline citations", async ({ page }) => {
  await page.getByRole("textbox").fill("What action items came out of the incident retro?");
  await page.getByRole("button", { name: "Send" }).click();

  await expect(page.getByText(/came out of the incident retro/)).toBeVisible();
  await expect(page.getByRole("button", { name: /incident retro @ 00:01:22/ })).toBeVisible();
  await expect(page.getByRole("button", { name: /incident retro @ 00:01:41/ })).toBeVisible();
});

test("clicking a citation opens the transcript panel with the cited turn", async ({ page }) => {
  await page.getByRole("textbox").fill("What action items came out of the incident retro?");
  await page.getByRole("button", { name: "Send" }).click();

  await page.getByRole("button", { name: /incident retro @ 00:01:22/ }).click();

  const panel = page.getByRole("dialog");
  await expect(panel).toBeVisible();
  await expect(panel.getByText("Cited at")).toBeVisible();
  await expect(
    panel.getByText("I'll update the deploy pipeline to enforce two approvals"),
  ).toBeVisible();

  await panel.getByRole("button", { name: "Close" }).click();
  await expect(panel).not.toBeVisible();
});
```

- [ ] **Step 2: Run the chat spec**

Run: `npm run test:e2e -- chat.spec.ts`
Expected: 2 passed. If the citation button name differs, read a snapshot and align the regex.

- [ ] **Step 3: Commit** (only if the user has authorized commits)

```bash
git add frontend/e2e/chat.spec.ts
git commit -m "test: add chat answer + citation panel E2E"
```

---

### Task 3: Guardrail spec — off-topic → "not discussed"

**Files:**
- Create: `frontend/e2e/chat-guardrail.spec.ts`

**Interfaces:**
- Consumes: `mockApi`, `OFF_TOPIC_QUESTION` from `./fixtures/api`.

- [ ] **Step 1: Write the guardrail spec**

Create `frontend/e2e/chat-guardrail.spec.ts`:
```ts
import { expect, test } from "@playwright/test";

import { mockApi, OFF_TOPIC_QUESTION } from "./fixtures/api";

test.beforeEach(async ({ page }) => {
  await mockApi(page);
  await page.goto("/chat");
});

test("off-topic question returns 'not discussed' with no citations", async ({ page }) => {
  await page.getByRole("textbox").fill(OFF_TOPIC_QUESTION);
  await page.getByRole("button", { name: "Send" }).click();

  await expect(page.getByText(/not discussed/i)).toBeVisible();
  await expect(page.getByRole("button", { name: /@ 00:/ })).toHaveCount(0);
});
```

- [ ] **Step 2: Run the guardrail spec**

Run: `npm run test:e2e -- chat-guardrail.spec.ts`
Expected: 1 passed.

- [ ] **Step 3: Commit** (only if the user has authorized commits)

```bash
git add frontend/e2e/chat-guardrail.spec.ts
git commit -m "test: add 'not discussed' guardrail E2E"
```

---

### Task 4: Insights spec — decisions, action items, key topics

**Files:**
- Create: `frontend/e2e/insights.spec.ts`

**Interfaces:**
- Consumes: `mockApi`. Default selected meeting is `MEETINGS[0]` = "team standup".

- [ ] **Step 1: Write the insights spec**

Create `frontend/e2e/insights.spec.ts`:
```ts
import { expect, test } from "@playwright/test";

import { mockApi } from "./fixtures/api";

test.beforeEach(async ({ page }) => {
  await mockApi(page);
  await page.goto("/insights");
});

test("insights page shows decisions, action items, and key topics", async ({ page }) => {
  await expect(page.getByRole("heading", { name: "Insights", level: 1 })).toBeVisible();

  await expect(page.getByText("Decisions")).toBeVisible();
  await expect(
    page.getByText("The analytics dashboard is being pushed to the next sprint to focus on checkout."),
  ).toBeVisible();

  await expect(page.getByText("Action Items")).toBeVisible();
  await expect(page.getByText("Wire up new error states for the checkout refactor")).toBeVisible();

  await expect(page.getByText("Key Topics")).toBeVisible();
  await expect(page.getByText("Checkout refactor progress")).toBeVisible();
});
```

- [ ] **Step 2: Run the insights spec**

Run: `npm run test:e2e -- insights.spec.ts`
Expected: 1 passed.

- [ ] **Step 3: Run the whole mocked suite**

Run: `npm run test:e2e`
Expected: 5 passed across meetings/chat/guardrail/insights.

- [ ] **Step 4: Commit** (only if the user has authorized commits)

```bash
git add frontend/e2e/insights.spec.ts
git commit -m "test: add insights page E2E"
```

---

### Task 5: Live smoke spec (@live, opt-in)

**Files:**
- Create: `frontend/e2e/live.smoke.spec.ts`

**Interfaces:**
- Consumes: nothing (no mocking). Requires `docker compose up` + real keys on `:5173`. Loose assertions only.

- [ ] **Step 1: Write the live smoke spec**

Create `frontend/e2e/live.smoke.spec.ts`:
```ts
import { expect, test } from "@playwright/test";

// @live — runs against the real stack; assertions stay loose so real LLM
// output never makes the suite flaky.

test("meetings page shows at least one real meeting", async ({ page }) => {
  await page.goto("/meetings");
  await expect(page.getByRole("heading", { name: "Meetings", level: 1 })).toBeVisible();
  await expect(page.locator("h3").first()).toBeVisible();
});

test("real chat returns a non-empty answer with a citation", async ({ page }) => {
  await page.goto("/chat");
  await page.getByRole("textbox").fill("What action items came out of the incident retro?");
  await page.getByRole("button", { name: "Send" }).click();

  // A citation button appears once the grounded answer streams in.
  await expect(page.getByRole("button", { name: /@ 00:/ }).first()).toBeVisible({
    timeout: 30_000,
  });
});

test("real chat refuses an off-topic question", async ({ page }) => {
  await page.goto("/chat");
  await page.getByRole("textbox").fill("What is the company's vacation policy?");
  await page.getByRole("button", { name: "Send" }).click();

  await expect(page.getByText(/not discussed/i)).toBeVisible({ timeout: 30_000 });
});
```

- [ ] **Step 2: Run the live smoke suite (stack must be up)**

Ensure `docker compose up -d` is running with real keys, then run:
`npm run test:e2e:live`
Expected: 3 passed. These call real Claude/Voyage; allow up to 30s per answer.

- [ ] **Step 3: Commit** (only if the user has authorized commits)

```bash
git add frontend/e2e/live.smoke.spec.ts
git commit -m "test: add opt-in live smoke E2E"
```

---

## Self-Review

**Spec coverage:**
- Two projects (mocked default + live @live) → Task 1 config. ✓
- Route interception of all four endpoints → Task 1 `api.ts`. ✓
- Five mocked flows (meetings, chat, panel, guardrail, insights) → Tasks 1–4. ✓
- Live smoke with loose assertions → Task 5. ✓
- npm scripts (`test:e2e`, `test:e2e:live`, `test:e2e:ui`) → Task 1 Step 2. ✓
- Out-of-scope items (visual regression, upload E2E, CI wiring) correctly omitted. ✓

**Placeholder scan:** No TBD/TODO; every step has complete code or an exact command. ✓

**Type consistency:** `mockApi(page)` signature identical across Tasks 1–4; fixture ids (`incident-retro`), timestamps (`00:01:22`/`00:01:41`), and citation button-name regexes (`/incident retro @ 00:01:22/`) match between `data.ts`, `chat.spec.ts`, and `live.smoke.spec.ts`. Transcript turn at `seconds: 82` aligns with citation `timestamp: "00:01:22"` so `findCitedIndex` highlights it. ✓

**Note on commits:** All commit steps are gated on the user authorizing commits — the repo currently has no baseline commit and the user has not asked to commit.
```
