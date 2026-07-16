"""Meeting/chunk persistence via a repository interface + a JSON-file implementation.

What: CRUD for meetings and their chunks, decoupled from storage details.
Why: Business logic depends on the `MeetingRepository` Protocol, so the JSON backing
     store can be swapped (e.g. Postgres) without touching services or routers.
"""

import json
from pathlib import Path
from typing import Protocol

from app.core.errors import NotFoundError
from app.models.chunk import Chunk
from app.models.meeting import Meeting
from app.models.transcript import ParsedTurn


class MeetingRepository(Protocol):
    """Storage contract for meetings, their chunks, and their transcript turns."""

    def save(
        self, meeting: Meeting, chunks: list[Chunk], turns: list[ParsedTurn]
    ) -> None: ...

    def list_meetings(self) -> list[Meeting]: ...

    def get_meeting(self, meeting_id: str) -> Meeting: ...

    def get_chunks(self, meeting_id: str) -> list[Chunk]: ...

    def get_turns(self, meeting_id: str) -> list[ParsedTurn]: ...

    def delete(self, meeting_id: str) -> None: ...


class JsonMeetingRepository:
    """Filesystem repository storing one JSON file per meeting and per chunk list."""

    def __init__(self, base_dir: str | Path) -> None:
        self._base = Path(base_dir)
        self._meetings_dir = self._base / "meetings"
        self._chunks_dir = self._base / "chunks"
        self._turns_dir = self._base / "transcripts"
        self._meetings_dir.mkdir(parents=True, exist_ok=True)
        self._chunks_dir.mkdir(parents=True, exist_ok=True)
        self._turns_dir.mkdir(parents=True, exist_ok=True)

    def _meeting_path(self, meeting_id: str) -> Path:
        return self._meetings_dir / f"{meeting_id}.json"

    def _chunks_path(self, meeting_id: str) -> Path:
        return self._chunks_dir / f"{meeting_id}.json"

    def _turns_path(self, meeting_id: str) -> Path:
        return self._turns_dir / f"{meeting_id}.json"

    def save(
        self, meeting: Meeting, chunks: list[Chunk], turns: list[ParsedTurn]
    ) -> None:
        self._meeting_path(meeting.id).write_text(
            meeting.model_dump_json(indent=2), encoding="utf-8"
        )
        self._chunks_path(meeting.id).write_text(
            json.dumps([c.model_dump(mode="json") for c in chunks], indent=2),
            encoding="utf-8",
        )
        self._turns_path(meeting.id).write_text(
            json.dumps([t.model_dump(mode="json") for t in turns], indent=2),
            encoding="utf-8",
        )

    def list_meetings(self) -> list[Meeting]:
        meetings = [
            Meeting.model_validate_json(path.read_text(encoding="utf-8"))
            for path in self._meetings_dir.glob("*.json")
        ]
        # Newest first for the UI.
        return sorted(meetings, key=lambda m: m.created_at, reverse=True)

    def get_meeting(self, meeting_id: str) -> Meeting:
        path = self._meeting_path(meeting_id)
        if not path.exists():
            raise NotFoundError(f"Meeting '{meeting_id}' not found.")
        return Meeting.model_validate_json(path.read_text(encoding="utf-8"))

    def get_chunks(self, meeting_id: str) -> list[Chunk]:
        path = self._chunks_path(meeting_id)
        if not path.exists():
            return []
        raw = json.loads(path.read_text(encoding="utf-8"))
        return [Chunk.model_validate(item) for item in raw]

    def get_turns(self, meeting_id: str) -> list[ParsedTurn]:
        path = self._turns_path(meeting_id)
        if not path.exists():
            return []
        raw = json.loads(path.read_text(encoding="utf-8"))
        return [ParsedTurn.model_validate(item) for item in raw]

    def delete(self, meeting_id: str) -> None:
        meeting_path = self._meeting_path(meeting_id)
        if not meeting_path.exists():
            raise NotFoundError(f"Meeting '{meeting_id}' not found.")
        meeting_path.unlink()
        self._chunks_path(meeting_id).unlink(missing_ok=True)
        self._turns_path(meeting_id).unlink(missing_ok=True)
