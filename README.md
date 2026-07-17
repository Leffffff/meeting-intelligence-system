# Meeting Intelligence System

Upload your meeting transcripts and ask questions about them in plain language. Answers come with clickable citations that jump to the exact moment in the transcript, and each meeting gets an automatic summary of decisions, action items, and key topics.

Under the hood it's a RAG pipeline: FastAPI handles parsing, embedding, and retrieval
The React frontend has three views: Meetings, Chat, and Insights.
If retrieval doesn't find anything relevant, the app says "not discussed" instead of making something up.

## Quick Setup

### Prerequisites

- Docker Desktop
- For local development: Python 3.12 + uv and Node 20+
- API keys: an Anthropic key (chat + insights) and a Voyage key (embeddings)

### Run with Docker

```bash
cp .env.example .env
# paste your ANTHROPIC_API_KEY and VOYAGE_API_KEY
docker compose up
```

Run and open:

Frontend: http://localhost:5173
API: http://localhost:8000
Health check: http://localhost:8000/api/health

### Run locally

**Backend**

```bash
cd backend
uv sync
uv run uvicorn app.main:app --reload --port 8000
```

**Frontend:**

```bash
cd frontend
npm install
npm run dev
```

## Architecture Overview

The system is two containers behind an nginx reverse proxy: React/Vite SPA served as static assets, and a FastAPI backend that owns all the RAG logic.
nginx serves the built frontend and transparently proxies every `/api/*` request to the backend.
Both containers share app-data, which is the only stateful thingin the system.

### Backend layers

The backend is organized by responsibility.
Files that change together live together:

The backend is six packages:
`api/` - thin FastAPI routers, no business logic
`ingestion/` - transcript parsing and chunking
`rag/` - embeddings, retrieval, and answer generation
`storage/` - a JSON-backed meeting repository
`models/` - schemas
`core/` - config, logging, and usage tracking

Dependencies flow `api -> services (ingestion/rag) -> storage`.
Services receive their embedder, vector store, repository, and LLM clients through `deps.py`.

### Ingestion lifecycle

When a transcript is uploaded (`POST /api/meetings`), `ingestion/service.py` runs
these steps in order:

Parse : `parser.py` detects the timestamp format and produces an ordered list of speaker turns

Chunk : `chunker.py` groups turns into overlapping, token-bounded chunks with IDs (`{meeting_id}:{index}`) so re-ingestion is idempotent

Embed : each chunk is embedded via the configured provider

Extract insights : pulls decisions, action items, and key topics

Persist : the `Meeting` record (with insights) is written to the JSON store, chunks go to the Chroma index, and the full ordered transcript is saved separately (`transcripts/{id}.json`)

### Query lifecycle

When a question comes in through POST /api/chat, the pipeline embeds it with the same model used for the chunks, then pulls the top-k nearest chunks from Chroma. If even the best match scores below a threshold, it returns "not discussed" right away - no LLM call, so no cost and no hallucinatiion. Otherwise the chunks go to Claude with a forced provide_answer tool that returns an answer plus citations. If the tool output comes back malformed, the endpoint falls back to "not discussed" instead of showing a broken answer.

### Persistence model

- JSON meeting store: the source of truth (metadata and insights), read by the list endpoints
- ChromaDB index: embedded/persistent, the only thing queried at retrieval time
- Transcript files: full ordered turns per meeting

### Frontend architecture

TanStack Query owns all server state through typed hooks (useMeetings, useChat, useTranscript, useHealth), each backed by a small client function in `api/` one per endpoint. Pages compose feature components built with shadcn/ui primitives. Errors are never silent: the client turns the backend's error envelope into a typed ApiError.

## RAG / LLM Approach & Decisions

LLM. Claude claude-sonnet-4-6

Embeddings. voyage-3-lite by default

Vector store. ChromaDB in embedded mode - good for running locally

Context. Chat is single-turn: each question is answered from retrieval alone, no conversation history. Multi-turn memory is good to have.

Insights. Extracted during ingestion with the same tool pattern

## Key Technical Decisions

The full log, one line per decision with reasoning, is in `DECISIONS.md`. The main ones:

- Forced tool use for citations - the structured-outputs API isn't supported on this model, and a forced tool gives the same validated shape.
- Embedded ChromaDB instead of pgvector, so the repo runs with zero setup. pgvector is the production swap, described below.
- Retrieval threshold lowered from 0.35 to 0.20 after testing on real transcripts showed false "not discussed" answers on valid questions.
- `storage/` package added on top of the original layout. The meeting repository sits behind a Protocol, so `rag/` stays purely the vector index and JSON can later be swapped for Postgres.

## Engineering Standards (Followed / Skipped)

Followed:

- Strict TypeScript with no any

- Business logic in plain testable units
- Backend tests with mocked LLM and embedding calls plus frontend smoke tests
- docker compose up verified from a clean clone with only .env added

Skipped:
Auth, Streaming responses, CI.

## Productionizing & Scaling

What it would take to run this beyond a laptop:

- Vector store: managed pgvector instead of embedded ChromaDB
- State: externalize usage stats to Redis or Postgres, move transcript files to S3, run replicas behind a load balancer
- Secrets: a secrets manager instead of .env
- Ingestion: prod needs a paid tier and a background queue so uploads return immediately
- Observability: ship logs and usage records to a real sink.

## How AI Tools Were Used

This project was built with Claude Code as a pair-programmer:

- Planned in phases: (scaffold -> ingestion -> RAG core -> insights -> hardening), with a review gate at the end of each phase before continuing.
- Test-driven: where it counts - parser, chunker, retrieval filter, the "not discussed" path, and insight retry and fallback all have tests with mocked LLM/embedding
- Live testing caught a real bug, the incident retro returned "not discussed". Inspecting the retrieval scores against real voyage-3-lite output led to the threshold retune (0.35 -> 0.20), documented with evidence in `DECISIONS.md`.
- Decisions not dictated by the spec were logged as they were made, rather than reconstructed afterward.

## What I'd Do Differently With More Time

- Streaming chat for perceived latency on longer answers.
- Background ingestion queue so uploads don't block on embedding and bulk imports don't hit provider rate limits.
- Multi-turn memory to follow-up questions carry context and mentioned above.
- Richer chunking: (semantic/overlap tuning) and a small retrieval-quality eval harness to measure it.
- CI: running both test suites plus E2E on every push.

## Screenshots

**Chat with grounded answer + citation side panel** - every claim links to the
exact transcript turn, highlighted in context:

![Chat with citation side panel](docs/screenshots/chat-citation-panel.png)

**Meetings** - uploaded transcripts with participants, dates, and durations:

![Meetings](docs/screenshots/meetings.png)

**Insights** - decisions, action items, and key topics auto-extracted per meeting:

![Insights](docs/screenshots/insights.png)
