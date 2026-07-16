"""Schemas produced by transcript parsing (pre-chunking)."""

from pydantic import BaseModel, Field


class ParsedTurn(BaseModel):
    """A single speaker turn extracted from a transcript.

    `line` is the normalised rendering used both for embedding text and citation
    snippets, so downstream code never re-formats a turn.
    """

    speaker: str
    timestamp: str  # normalised HH:MM:SS
    seconds: int = Field(ge=0)
    text: str
    line: str
    token_count: int = Field(ge=0)


class ParsedTranscript(BaseModel):
    """Result of parsing a transcript file into ordered turns plus derived metadata."""

    turns: list[ParsedTurn]
    participants: list[str]
    duration_seconds: int = Field(ge=0)


class TranscriptTurn(BaseModel):
    """A turn as exposed to the frontend for the citation side panel."""

    speaker: str
    timestamp: str
    seconds: int = Field(ge=0)
    text: str


class TranscriptResponse(BaseModel):
    """Ordered transcript turns for a single meeting."""

    meeting_id: str
    turns: list[TranscriptTurn]
