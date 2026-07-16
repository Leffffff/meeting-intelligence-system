# Decisions

Decisions not dictated by `req.md`, with one line of reasoning each. Newest first.

## Post-build tuning (from live testing)

- **Lowered `RETRIEVAL_SCORE_THRESHOLD` default from 0.35 → 0.20.** Live testing with real
  voyage-3-lite embeddings showed relevant matches scoring ~0.26–0.48 and off-topic
  questions ~0.18; the 0.35 default produced false "not discussed" answers on valid
  questions. 0.20 accepts relevant hits while still rejecting unrelated ones. Remains
  env-tunable.

## Phase 5 — Hardening

- **Sample transcripts live in the frontend (`src/samples/*.txt`, imported via Vite
  `?raw`) and are uploaded through the normal API by the "Load samples" button.** Keeps
  one canonical copy (no drift), exercises the real ingestion path, and covers all three
  supported formats (bracket `HH:MM:SS`, bracket `MM:SS`, `Speaker (MM:SS):`).
- **`/api/stats` reads the in-memory usage recorder** built in Phase 3; a per-request
  access-log middleware was added for observability polish (method, path, status,
  latency as JSON).
- **Compose persists both the JSON store and the Chroma index on one `app-data` volume**
  (`DATA_DIR=/data`, `CHROMA_PERSIST_DIR=/data/chroma`), so meetings survive restarts.
- **The stack comes up healthy without API keys** — `/api/health` needs none, so
  `docker compose up` from a clean clone with only `.env` added works; keys are only
  required to exercise chat/upload/insights (the user's to add).
- **README written post-build** at the author's request (the spec had reserved it as
  headings-only); the running decision log continues to live here in `DECISIONS.md`.
- **Playwright E2E suite added post-build** (`frontend/e2e/`): a deterministic `mocked`
  project (route-intercepted `/api/*`, the CI gate) plus an opt-in `live` project
  (`@live`, real stack, loose assertions). See
  `docs/superpowers/specs/2026-07-15-playwright-e2e-design.md`.

## Phase 4 — Insights

- **Insights shape: `decisions: string[]`, `action_items: [{task, owner?, due?}]`,
  `key_topics: string[]`.** Decisions are plain strings (the spec lists `decisions[]`
  with no sub-structure); action items carry the required `task` plus optional
  owner/due, left empty when not stated.
- **Extraction runs synchronously during ingestion and never raises.** Validation
  failure triggers one retry, then stores empty insights with a logged warning (per
  spec); API/transport errors also degrade to empty so a flaky model call can't fail an
  otherwise-successful upload. Uses the same forced-tool-use pattern as chat.
- **Insights live on the `Meeting` record**, so the list endpoint already carries them —
  the Insights page reads from the meetings list rather than a separate detail fetch.
- **The action-item checkbox is local UI state only.** It's a progress-tracking
  convenience (strike-through when checked); "done" status is not persisted, which keeps
  the API surface fixed and avoids inventing a mutation the spec didn't define.

## Phase 3 — RAG core

- **Structured citations via forced tool-use, not `output_config.format`.** Anthropic's
  structured-outputs feature isn't supported on `claude-sonnet-4-6`; a forced
  `provide_answer` tool gives the same validated `{answer, citations}` and is broadly
  supported. On malformed/absent tool output the client degrades to "not discussed".
- **OpenAI embedding fallback uses a direct `httpx` call, not the `openai` SDK.** Keeps
  the dependency surface small while satisfying the "swappable via env var" requirement.
- **Transcript turns are persisted separately (`transcripts/{id}.json`) and served by a
  new `GET /api/meetings/{id}/transcript`.** The citation side panel needs the full
  ordered transcript to scroll to and highlight the cited turn; reconstructing it from
  overlapping chunks would be lossy.
- **Cosine similarity; relevance score = `1 - distance`; "not discussed" threshold 0.35.**
  Chroma collection created with `hnsw:space=cosine`; the threshold is an env-tunable
  guardrail (`RETRIEVAL_SCORE_THRESHOLD`) and the default is a starting point to tune
  against real data.
- **Embedding happens synchronously during upload.** Matches the fixed API contract
  ("upload → parses, chunks, embeds"); if the embedding provider is unavailable the
  upload returns a clean 502 rather than persisting an unsearchable meeting silently.
- **Usage recorder is in-memory (observability built now, `/api/stats` endpoint in
  Phase 5).** Every LLM and embedding call is logged (model, tokens, latency, cost) and
  aggregated; a process-local store fits the zero-infra design and is swappable later.
- **Cost figures come from a configurable rate table (`core/pricing.py`).** Marked as
  "verify before billing"; Claude Sonnet 4.6 = $3/$15 per 1M tokens.
- **Chat is single-turn RAG (no conversation history sent to the model).** The spec's
  contract is `{question, meeting_id?} → {answer, citations[]}` with "non-streaming is
  fine"; each question is answered independently from retrieval. Messages are kept in
  React state only (not persisted). Multi-turn memory is future work.

## Phase 2 — Ingestion

- **Added a `storage/` package (not in the fixed layout).** The layout has no home for
  persisting meeting metadata; `storage/` holds the source-of-truth repository while
  `rag/` stays the vector index only. JSON-file backing behind a `MeetingRepository`
  Protocol so it can be swapped for Postgres later.
- **`Meeting.title` derived from the filename; `Meeting.date` = upload date (UTC).**
  Transcripts carry neither a title nor a date, so these are derived; a future upload
  form could let users override them.
- **Token counting uses tiktoken with a `chars/4` fallback.** tiktoken fetches its vocab
  over the network on first use; the fallback keeps ingestion working offline/in CI. The
  exact voyage/Claude tokenizer is a drop-in swap.
- **Chunk IDs are deterministic (`{meeting_id}:{index}`).** Stable IDs make the vector
  store idempotent (Phase 3) and tests deterministic.
- **Multi-file upload is sequential + fail-fast.** On the first unparseable file the
  request returns 422; files earlier in the same request stay persisted. Simple and fine
  for the common single-file case — transactional multi-file ingest is future work.
- **Dropzone accepts `.txt` / `.md` / `.vtt`.** Common plain-text transcript exports; the
  parser is lenient regardless of extension.
- **"Load sample transcripts" button deferred to Phase 5.** The spec bundles the sample
  transcripts in the hardening phase, so the button lands with them.

## Phase 1 — Scaffold

- **Pages are Meetings / Chat / Insights (no separate Upload page).** The frontend
  requirements fold the upload zone into the Meetings page, so a dedicated Upload route
  would be redundant. `/` redirects to `/meetings`.
- **npm as the frontend package manager.** Node 24 ships npm; adding pnpm/yarn would be
  extra tooling for no benefit at this scale.
- **React pinned to 18.3 explicitly.** The spec fixes React 18, but Vite's current
  scaffold defaults to React 19 — pinning in `package.json` prevents drift.
- **Tailwind v3 (not v4) + shadcn "new-york" style.** shadcn/ui targets Tailwind v3's
  config/CSS-variable model; v4 would need a different setup for no gain here.
- **shadcn configured by hand (components.json + primitives) rather than `shadcn init`.**
  The initializer is interactive; committing the config makes the scaffold reproducible.
- **Frontend served by nginx in Docker, proxying `/api` to the backend.** Static assets
  need no Node runtime in production; nginx also gives us the SPA fallback and API proxy.
- **Single accent color = indigo (`--primary: 243 75% 59%`), slate neutrals, dark-mode
  via `class`.** Matches the "clean, calm, professional, one accent color" intent.
- **API error envelope `{ success, data, error: { code, message } }`.** One consistent
  shape lets the frontend map backend error codes to toasts/inline states uniformly.
- **Backend Docker healthcheck uses a Python urllib one-liner, not curl.** The slim
  image has no curl; avoiding an extra package keeps the image lean.
