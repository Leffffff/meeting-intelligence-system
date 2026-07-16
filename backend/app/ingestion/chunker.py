"""Chunker: pack consecutive speaker turns into retrieval units.

Rules (from the spec):
- Never split mid-turn.
- Target ~600-900 tokens per chunk.
- 1-turn overlap between consecutive chunks (context continuity for retrieval).
- Preserve speaker names and start/end timestamps as metadata.
"""

from app.ingestion.parser import _unique_in_order
from app.models.chunk import Chunk
from app.models.transcript import ParsedTurn

DEFAULT_MAX_TOKENS = 900
DEFAULT_OVERLAP_TURNS = 1


def _build_chunk(meeting_id: str, index: int, turns: list[ParsedTurn]) -> Chunk:
    """Assemble a Chunk from a non-empty list of consecutive turns."""
    text = "\n".join(turn.line for turn in turns)
    return Chunk(
        id=f"{meeting_id}:{index}",
        meeting_id=meeting_id,
        chunk_index=index,
        text=text,
        speakers=_unique_in_order(turn.speaker for turn in turns),
        start_ts=turns[0].timestamp,
        end_ts=turns[-1].timestamp,
        start_seconds=turns[0].seconds,
        end_seconds=turns[-1].seconds,
        token_count=sum(turn.token_count for turn in turns),
    )


def chunk_turns(
    turns: list[ParsedTurn],
    meeting_id: str,
    *,
    max_tokens: int = DEFAULT_MAX_TOKENS,
    overlap_turns: int = DEFAULT_OVERLAP_TURNS,
) -> list[Chunk]:
    """Group turns into overlapping chunks respecting the token window and turn integrity.

    A chunk is filled with consecutive turns until the next turn would exceed
    `max_tokens`; the ~600 lower bound emerges naturally. A turn larger than
    `max_tokens` becomes its own chunk (it is never split). Consecutive chunks
    share `overlap_turns` turn(s) for retrieval context continuity.
    """
    if not turns:
        return []

    chunks: list[Chunk] = []
    start = 0
    index = 0
    total = len(turns)

    while start < total:
        tokens = 0
        end = start
        while end < total:
            next_tokens = turns[end].token_count
            # Close the chunk if it is non-empty and the next turn would overflow.
            if end > start and tokens + next_tokens > max_tokens:
                break
            tokens += next_tokens
            end += 1

        chunks.append(_build_chunk(meeting_id, index, turns[start:end]))
        index += 1

        if end >= total:
            break

        # Advance with a 1-turn overlap, but always make forward progress.
        start = max(start + 1, end - overlap_turns)

    return chunks
