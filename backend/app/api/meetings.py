"""Meetings router: upload, list, detail, transcript, delete. Thin — logic in services."""

from fastapi import APIRouter, Depends, File, UploadFile, status

from app.api.deps import (
    get_embedding_client,
    get_insights_extractor,
    get_meeting_repository,
    get_vector_store,
)
from app.core.config import get_settings
from app.core.errors import GuardrailError
from app.ingestion.service import ingest_transcript
from app.models.meeting import Meeting
from app.models.transcript import TranscriptResponse, TranscriptTurn
from app.rag.embeddings import EmbeddingClient
from app.rag.insights import InsightsExtractor
from app.rag.vector_store import VectorStore
from app.storage.meeting_repository import MeetingRepository

router = APIRouter(prefix="/meetings", tags=["meetings"])


@router.post("", response_model=list[Meeting], status_code=status.HTTP_201_CREATED)
async def upload_meetings(
    files: list[UploadFile] = File(...),
    repository: MeetingRepository = Depends(get_meeting_repository),
    embedder: EmbeddingClient = Depends(get_embedding_client),
    vector_store: VectorStore = Depends(get_vector_store),
    extractor: InsightsExtractor = Depends(get_insights_extractor),
) -> list[Meeting]:
    """Ingest one or more transcript files and return their meeting summaries."""
    settings = get_settings()
    meetings: list[Meeting] = []
    for file in files:
        content = await file.read()
        if len(content) > settings.max_upload_bytes:
            raise GuardrailError(
                f"'{file.filename}' exceeds the {settings.max_upload_bytes} byte limit."
            )
        filename = file.filename or "transcript.txt"
        meetings.append(
            ingest_transcript(
                filename, content, repository, embedder, vector_store, extractor
            )
        )
    return meetings


@router.get("", response_model=list[Meeting])
async def list_meetings(
    repository: MeetingRepository = Depends(get_meeting_repository),
) -> list[Meeting]:
    """List ingested meetings, newest first."""
    return repository.list_meetings()


@router.get("/{meeting_id}", response_model=Meeting)
async def get_meeting(
    meeting_id: str,
    repository: MeetingRepository = Depends(get_meeting_repository),
) -> Meeting:
    """Return a single meeting including (from Phase 4) its insights."""
    return repository.get_meeting(meeting_id)


@router.get("/{meeting_id}/transcript", response_model=TranscriptResponse)
async def get_transcript(
    meeting_id: str,
    repository: MeetingRepository = Depends(get_meeting_repository),
) -> TranscriptResponse:
    """Return the full ordered transcript so the UI can render the citation panel."""
    # Raises NotFoundError → 404 if the meeting does not exist.
    repository.get_meeting(meeting_id)
    turns = repository.get_turns(meeting_id)
    return TranscriptResponse(
        meeting_id=meeting_id,
        turns=[
            TranscriptTurn(
                speaker=t.speaker,
                timestamp=t.timestamp,
                seconds=t.seconds,
                text=t.text,
            )
            for t in turns
        ],
    )


@router.delete("/{meeting_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_meeting(
    meeting_id: str,
    repository: MeetingRepository = Depends(get_meeting_repository),
    vector_store: VectorStore = Depends(get_vector_store),
) -> None:
    """Delete a meeting, its chunks/transcript, and its vectors."""
    repository.delete(meeting_id)
    vector_store.delete_meeting(meeting_id)