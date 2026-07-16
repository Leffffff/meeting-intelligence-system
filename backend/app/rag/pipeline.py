"""Answer pipeline: embed → retrieve → guardrail → generate → map citations.

What: The end-to-end RAG flow behind POST /api/chat.
Why: Keeps retrieval, the "not discussed" threshold guardrail, and citation mapping in
     one testable function, independent of the web layer.
"""

from app.core.logging import get_logger
from app.models.chat import ChatResponse, Citation
from app.models.chunk import RetrievedChunk
from app.rag.embeddings import EmbeddingClient
from app.rag.llm import AnswerClient
from app.rag.prompts import NOT_DISCUSSED, source_label
from app.rag.vector_store import VectorStore

logger = get_logger(__name__)

_SNIPPET_MAX = 240


def _not_discussed() -> ChatResponse:
    return ChatResponse(answer=NOT_DISCUSSED, citations=[])


def _map_citations(
    result_citations: list[object], chunks: list[RetrievedChunk]
) -> list[Citation]:
    """Resolve model source labels back to retrieved chunks, de-duplicated."""
    by_label = {source_label(i): chunk for i, chunk in enumerate(chunks)}
    seen: set[tuple[str, str]] = set()
    citations: list[Citation] = []
    for raw in result_citations:
        chunk = by_label.get(getattr(raw, "source", ""))
        if chunk is None:
            continue
        timestamp = getattr(raw, "timestamp", "") or chunk.start_ts
        key = (chunk.chunk_id, timestamp)
        if key in seen:
            continue
        seen.add(key)
        snippet = (getattr(raw, "snippet", "") or chunk.text)[:_SNIPPET_MAX]
        citations.append(
            Citation(
                meeting_id=chunk.meeting_id,
                meeting_title=chunk.meeting_title,
                timestamp=timestamp,
                snippet=snippet,
                chunk_id=chunk.chunk_id,
            )
        )
    return citations


def answer_question(
    question: str,
    meeting_id: str | None,
    *,
    embedder: EmbeddingClient,
    vector_store: VectorStore,
    answer_client: AnswerClient,
    top_k: int,
    score_threshold: float,
) -> ChatResponse:
    """Answer a question over the transcript corpus (optionally scoped to a meeting)."""
    query_embedding = embedder.embed_query(question)
    retrieved = vector_store.query(query_embedding, top_k, meeting_id)

    top_score = retrieved[0].score if retrieved else None
    logger.info(
        "retrieval",
        meeting_id=meeting_id,
        results=len(retrieved),
        top_score=round(top_score, 4) if top_score is not None else None,
    )

    # Guardrail: empty or below-threshold retrieval → refuse to answer from thin air.
    if not retrieved or retrieved[0].score < score_threshold:
        return _not_discussed()

    result = answer_client.answer(question, retrieved)
    citations = _map_citations(list(result.citations), retrieved)
    return ChatResponse(answer=result.answer, citations=citations)
