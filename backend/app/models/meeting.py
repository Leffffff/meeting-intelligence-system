"""Meeting schema: the top-level ingested artifact returned by the API."""

from datetime import date as date_type
from datetime import datetime

from pydantic import BaseModel, Field

from app.models.insights import Insights


class Meeting(BaseModel):
    """A single ingested meeting and its derived metadata.

    Chunks are stored separately (see the repository); `chunk_count` is the join key
    for the UI. `insights` is populated by the extraction pass during ingestion.
    """

    id: str
    title: str
    date: date_type
    filename: str
    participants: list[str]
    duration_seconds: int = Field(ge=0)
    chunk_count: int = Field(ge=0)
    created_at: datetime
    insights: Insights | None = None
