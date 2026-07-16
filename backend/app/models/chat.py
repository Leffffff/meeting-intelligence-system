"""Chat request/response schemas."""

from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    """Body for POST /api/chat."""

    question: str = Field(min_length=1)
    meeting_id: str | None = None


class Citation(BaseModel):
    """A clickable citation pointing at a transcript moment.

    `chunk_id` lets the frontend open the source chunk; `timestamp` positions the
    side panel; `snippet` is the quoted turn text.
    """

    meeting_id: str
    meeting_title: str
    timestamp: str
    snippet: str
    chunk_id: str


class ChatResponse(BaseModel):
    """Response for POST /api/chat."""

    answer: str
    citations: list[Citation]
