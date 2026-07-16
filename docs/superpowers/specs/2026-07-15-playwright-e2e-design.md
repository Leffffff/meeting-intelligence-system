# Playwright E2E Suite — Design

**Date:** 2026-07-15
**Status:** Approved (design)

## Goal

Add a headless, CI-runnable end-to-end test suite for the Meeting Intelligence
System frontend that codifies the five user flows already verified by hand:
Meetings list, Chat RAG answer + citations, citation panel, "not discussed"
guardrail, and the Insights page.

## Strategy: layered (mocked default + opt-in live)

Two Playwright projects in a single `playwright.config.ts`:

- **`mocked`** — the default CI gate. Every test intercepts `/api/*` with
  `page.route()` and fixed JSON fixtures. Deterministic, fast, needs no backend
  and no API keys. This is what runs in CI and on `npm run test:e2e`.
- **`live`** — opt-in, selected by the `@live` tag (`grep: /@live/`). No
  interception; runs against the real docker-compose stack already serving
  `http://localhost:5173`. Assertions are deliberately **loose** (answer is
  non-empty, at least one citation button exists, off-topic → "not discussed")
  so real, non-deterministic LLM output never makes the suite flaky.

Rationale: the backend already has 35 tests with mocked LLM/embeddings. The
mocked E2E project protects UI behavior deterministically; the live project is a
thin smoke test that real RAG still works end-to-end. Exact LLM wording is never
asserted anywhere.

## Layout

```
frontend/
  playwright.config.ts          # projects: "mocked" (default) + "live" (@live)
  e2e/
    fixtures/data.ts            # sample meetings / insights / chat-answer payloads
    fixtures/api.ts             # route-interception helpers built on data.ts
    meetings.spec.ts            # list renders, participants/durations, API-online badge
    chat.spec.ts               # RAG answer + inline citations, citation panel opens
    chat-guardrail.spec.ts     # off-topic question → "not discussed", no citations
    insights.spec.ts           # decisions / action items / key topics render
    live.smoke.spec.ts         # @live: real stack, loose assertions
```

## Web server handling

Single `webServer` entry runs `npm run dev` (Vite) at `http://localhost:5173`
with `reuseExistingServer: true`, so:

- **Locally** — Playwright reuses whatever already serves `:5173` (the running
  docker stack). Mocked tests intercept `/api/*` regardless of what's behind the
  port; live tests hit the real docker backend.
- **CI (mocked only)** — Playwright starts Vite itself. Route interception
  catches every `/api/*` call before it leaves the browser, so no backend is
  required.

The `live` project **reuses the already-running docker stack** — Playwright does
not orchestrate Docker.

## npm scripts

- `test:e2e` → mocked project only (CI gate)
- `test:e2e:live` → live project (assumes `docker compose up` + real keys)
- `test:e2e:ui` → Playwright UI mode for debugging

## Assertions per spec

Mocked specs mirror the manual walkthrough exactly:

- **meetings** — three seeded meetings render with title, date, duration,
  participant chips; sidebar shows "API online".
- **chat** — typing a question and clicking Send renders the fixture answer with
  inline citation buttons; clicking a citation opens the transcript side panel
  containing the cited turn; closing it returns to the conversation.
- **chat-guardrail** — an off-topic question renders the "not discussed" answer
  and no citation buttons.
- **insights** — the selected meeting shows its decisions, action items (with
  owner/due columns), and key topics.

Live smoke (`@live`): load Meetings and assert ≥1 meeting; ask one on-topic
question and assert a non-empty answer with ≥1 citation; ask one off-topic
question and assert "not discussed".

## Out of scope (YAGNI)

- No visual-regression / screenshot diffing.
- No upload-flow E2E in the mocked project (multipart + real ingestion is better
  covered by the backend tests; live upload would burn Voyage rate limit).
- No CI workflow file changes in this task — scripts only; wiring into CI is a
  follow-up.
