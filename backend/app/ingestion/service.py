"""Ingestion orchestration: bytes in, a persisted Meeting out.

What: Decode → parse → chunk → build Meeting → persist, for a single uploaded file.
Why: Keeps the router thin and gives a single unit-testable entry point for ingestion.
     Embedding (Phase 3) and insight extraction (Phase 4) hook in here later.
"""

import uuid
from datetime import datetime, timezone
from pathlib import Path

from app.core.logging import get_logger
from app.ingestion.chunker import chunk_turns
from app.ingestion.parser import parse_transcript
from app.models.meeting import Meeting
from app.rag.embeddings import EmbeddingClient
from app.rag.insights import InsightsExtractor
from app.rag.vector_store import VectorStore
from app.storage.meeting_repository import MeetingRepository

logger = get_logger(__name__)


def _title_from_filename(filename: str) -> str:
    """Derive a human title from a filename (stem, separators → spaces)."""
    stem = Path(filename).stem.replace("_", " ").replace("-", " ").strip()
    return stem or "Untitled meeting"


def ingest_transcript(
    filename: str,
    content: bytes,
    repository: MeetingRepository,
    embedder: EmbeddingClient,
    vector_store: VectorStore,
    extractor: InsightsExtractor,
) -> Meeting:
    """Parse, chunk, embed, extract insights, index, and persist one transcript file.

    Raises ValidationError (from the parser) if the file has no detectable structure,
    or UpstreamError if embedding fails. Insight extraction never raises — it degrades
    to empty insights on failure.
    """
    text = content.decode("utf-8", errors="replace")
    parsed = parse_transcript(text)

    meeting_id = uuid.uuid4().hex
    title = _title_from_filename(filename)
    chunks = chunk_turns(parsed.turns, meeting_id)
    now = datetime.now(timezone.utc)

    # Embed first (may fail → 502), then run the resilient insights pass.
    embeddings = embedder.embed_documents([chunk.text for chunk in chunks])
    transcript_text = "\n".join(turn.line for turn in parsed.turns)
    insights = extractor.extract(title, transcript_text)

    meeting = Meeting(
        id=meeting_id,
        title=title,
        date=now.date(),
        filename=filename,
        participants=parsed.participants,
        duration_seconds=parsed.duration_seconds,
        chunk_count=len(chunks),
        created_at=now,
        insights=insights,
    )
    repository.save(meeting, chunks, parsed.turns)
    vector_store.add(meeting, chunks, embeddings)

    logger.info(
        "ingested_meeting",
        meeting_id=meeting_id,
        filename=filename,
        turns=len(parsed.turns),
        chunks=len(chunks),
        participants=len(parsed.participants),
        decisions=len(insights.decisions),
        action_items=len(insights.action_items),
    )
    return meeting
