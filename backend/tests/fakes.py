"""In-memory fakes for embeddings, vector store, and the answer client.

Used to keep tests free of any real LLM / embedding / Chroma calls, per the spec's
"mock all LLM/embedding calls" requirement.
"""

from app.models.chunk import Chunk, RetrievedChunk
from app.models.insights import Insights
from app.models.meeting import Meeting
from app.rag.llm import AnswerResult


class FakeEmbeddingClient:
    """Returns fixed-size zero vectors; records nothing."""

    model = "fake-embed"

    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        return [[0.0] for _ in texts]

    def embed_query(self, text: str) -> list[float]:
        return [0.0]


class FakeVectorStore:
    """Returns preset results and records add/delete calls."""

    def __init__(self, results: list[RetrievedChunk] | None = None) -> None:
        self.results = results or []
        self.added: list[str] = []
        self.deleted: list[str] = []

    def add(
        self, meeting: Meeting, chunks: list[Chunk], embeddings: list[list[float]]
    ) -> None:
        self.added.append(meeting.id)

    def query(
        self, embedding: list[float], top_k: int, meeting_id: str | None = None
    ) -> list[RetrievedChunk]:
        items = [
            c
            for c in self.results
            if meeting_id is None or c.meeting_id == meeting_id
        ]
        return items[:top_k]

    def delete_meeting(self, meeting_id: str) -> None:
        self.deleted.append(meeting_id)


class FakeAnswerClient:
    """Returns a preset AnswerResult and records the questions it was asked."""

    def __init__(self, result: AnswerResult) -> None:
        self.result = result
        self.calls: list[str] = []

    def answer(self, question: str, chunks: list[RetrievedChunk]) -> AnswerResult:
        self.calls.append(question)
        return self.result


class FakeInsightsExtractor:
    """Returns preset insights and records the transcripts it was asked to process."""

    def __init__(self, insights: Insights | None = None) -> None:
        self.insights = insights or Insights()
        self.calls: list[str] = []

    def extract(self, meeting_title: str, transcript: str) -> Insights:
        self.calls.append(meeting_title)
        return self.insights


def make_retrieved(
    chunk_id: str, meeting_id: str, score: float, text: str = "Some transcript text."
) -> RetrievedChunk:
    """Convenience builder for a RetrievedChunk with a given score."""
    return RetrievedChunk(
        chunk_id=chunk_id,
        meeting_id=meeting_id,
        meeting_title="Planning Call",
        chunk_index=0,
        text=text,
        speakers=["Sarah", "Mike"],
        start_ts="00:00:03",
        end_ts="00:00:25",
        score=score,
    )
