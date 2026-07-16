"""Vector store wrapper around ChromaDB (embedded/persistent).

What: Index chunk embeddings and run top-k similarity search filtered by meeting.
Why: The spec fixes ChromaDB in embedded mode; this wrapper keeps Chroma's API out of
     the retriever/pipeline and lets tests substitute an in-memory fake.
"""

from typing import Any, Protocol

from app.core.logging import get_logger
from app.models.chunk import Chunk, RetrievedChunk
from app.models.meeting import Meeting

logger = get_logger(__name__)

_COLLECTION = "chunks"


class VectorStore(Protocol):
    """Persistence + similarity search for chunk embeddings."""

    def add(
        self, meeting: Meeting, chunks: list[Chunk], embeddings: list[list[float]]
    ) -> None: ...

    def query(
        self, embedding: list[float], top_k: int, meeting_id: str | None = None
    ) -> list[RetrievedChunk]: ...

    def delete_meeting(self, meeting_id: str) -> None: ...


class ChromaVectorStore:
    """ChromaDB-backed vector store using cosine similarity."""

    def __init__(self, persist_dir: str) -> None:
        import chromadb

        # Typed as Any: Chroma's add/query signatures expect ndarray-ish unions that
        # our plain float lists satisfy at runtime but not at the type level.
        self._client: Any = chromadb.PersistentClient(path=persist_dir)
        self._collection: Any = self._client.get_or_create_collection(
            name=_COLLECTION, metadata={"hnsw:space": "cosine"}
        )

    def add(
        self, meeting: Meeting, chunks: list[Chunk], embeddings: list[list[float]]
    ) -> None:
        if not chunks:
            return
        self._collection.add(
            ids=[chunk.id for chunk in chunks],
            embeddings=embeddings,
            documents=[chunk.text for chunk in chunks],
            metadatas=[
                {
                    "meeting_id": meeting.id,
                    "meeting_title": meeting.title,
                    "chunk_index": chunk.chunk_index,
                    "speakers": ", ".join(chunk.speakers),
                    "start_ts": chunk.start_ts,
                    "end_ts": chunk.end_ts,
                }
                for chunk in chunks
            ],
        )
        logger.info("indexed_chunks", meeting_id=meeting.id, count=len(chunks))

    def query(
        self, embedding: list[float], top_k: int, meeting_id: str | None = None
    ) -> list[RetrievedChunk]:
        where = {"meeting_id": meeting_id} if meeting_id else None
        result = self._collection.query(
            query_embeddings=[embedding],
            n_results=top_k,
            where=where,
            include=["documents", "metadatas", "distances"],
        )
        return _to_retrieved_chunks(result)

    def delete_meeting(self, meeting_id: str) -> None:
        self._collection.delete(where={"meeting_id": meeting_id})
        logger.info("deleted_chunks", meeting_id=meeting_id)


def _to_retrieved_chunks(result: Any) -> list[RetrievedChunk]:
    """Convert a Chroma query result into RetrievedChunk objects (cosine → score)."""

    def first(key: str) -> list[Any]:
        value = result.get(key)
        return list(value[0]) if value else []

    ids = first("ids")
    documents = first("documents")
    metadatas = first("metadatas")
    distances = first("distances")

    chunks: list[RetrievedChunk] = []
    for chunk_id, document, metadata, distance in zip(
        ids, documents, metadatas, distances
    ):
        speakers_raw = str(metadata.get("speakers", ""))
        chunks.append(
            RetrievedChunk(
                chunk_id=str(chunk_id),
                meeting_id=str(metadata.get("meeting_id", "")),
                meeting_title=str(metadata.get("meeting_title", "")),
                chunk_index=int(metadata.get("chunk_index", 0)),
                text=str(document),
                speakers=[s.strip() for s in speakers_raw.split(",") if s.strip()],
                start_ts=str(metadata.get("start_ts", "")),
                end_ts=str(metadata.get("end_ts", "")),
                # Cosine distance in [0, 2] → similarity in [-1, 1].
                score=1.0 - float(distance),
            )
        )
    return chunks
