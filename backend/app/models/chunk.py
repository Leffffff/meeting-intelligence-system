"""Chunk schema: a retrieval unit of one or more consecutive speaker turns."""

from pydantic import BaseModel, Field


class Chunk(BaseModel):
    """A contiguous group of turns with preserved speaker/time metadata.

    Stored as the source of truth and (from Phase 3) indexed in the vector store.
    """

    id: str
    meeting_id: str
    chunk_index: int = Field(ge=0)
    text: str
    speakers: list[str]
    start_ts: str  # HH:MM:SS of the first turn
    end_ts: str  # HH:MM:SS of the last turn
    start_seconds: int = Field(ge=0)
    end_seconds: int = Field(ge=0)
    token_count: int = Field(ge=0)


class RetrievedChunk(BaseModel):
    """A chunk returned from vector search, with its similarity score and meeting title."""

    chunk_id: str
    meeting_id: str
    meeting_title: str
    chunk_index: int = Field(ge=0)
    text: str
    speakers: list[str]
    start_ts: str
    end_ts: str
    score: float
