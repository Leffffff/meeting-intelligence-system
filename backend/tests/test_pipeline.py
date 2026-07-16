"""Pipeline tests: retrieval filter, the 'not discussed' path, and citation mapping."""

from app.rag.llm import AnswerResult, RawCitation
from app.rag.pipeline import answer_question
from app.rag.prompts import NOT_DISCUSSED
from tests.fakes import (
    FakeAnswerClient,
    FakeEmbeddingClient,
    FakeVectorStore,
    make_retrieved,
)

_ANSWER = AnswerResult(
    answer="They decided to postpone [Planning Call @ 00:00:15].",
    citations=[RawCitation(source="S1", timestamp="00:00:15", snippet="postpone")],
)


def _run(vector_store: FakeVectorStore, answer_client: FakeAnswerClient, **kwargs):
    return answer_question(
        "What did they decide?",
        kwargs.get("meeting_id"),
        embedder=FakeEmbeddingClient(),
        vector_store=vector_store,
        answer_client=answer_client,
        top_k=kwargs.get("top_k", 8),
        score_threshold=kwargs.get("score_threshold", 0.35),
    )


def test_empty_retrieval_returns_not_discussed() -> None:
    answer_client = FakeAnswerClient(_ANSWER)
    response = _run(FakeVectorStore(results=[]), answer_client)

    assert response.answer == NOT_DISCUSSED
    assert response.citations == []
    # The LLM must not be called when nothing is retrieved.
    assert answer_client.calls == []


def test_below_threshold_returns_not_discussed() -> None:
    answer_client = FakeAnswerClient(_ANSWER)
    store = FakeVectorStore(results=[make_retrieved("m1:0", "m1", score=0.10)])

    response = _run(store, answer_client, score_threshold=0.35)

    assert response.answer == NOT_DISCUSSED
    assert answer_client.calls == []


def test_above_threshold_answers_with_mapped_citations() -> None:
    answer_client = FakeAnswerClient(_ANSWER)
    store = FakeVectorStore(results=[make_retrieved("m1:0", "m1", score=0.82)])

    response = _run(store, answer_client)

    assert answer_client.calls == ["What did they decide?"]
    assert "postpone" in response.answer
    assert len(response.citations) == 1
    citation = response.citations[0]
    assert citation.chunk_id == "m1:0"
    assert citation.meeting_id == "m1"
    assert citation.timestamp == "00:00:15"
    assert citation.snippet == "postpone"


def test_retrieval_is_filtered_by_meeting_id() -> None:
    answer_client = FakeAnswerClient(_ANSWER)
    store = FakeVectorStore(
        results=[
            make_retrieved("m1:0", "m1", score=0.9),
            make_retrieved("m2:0", "m2", score=0.9),
        ]
    )

    response = _run(store, answer_client, meeting_id="m2")

    # Only the m2 chunk is in scope, so the single citation resolves to it.
    assert response.citations[0].meeting_id == "m2"


def test_unknown_citation_source_is_dropped() -> None:
    answer_client = FakeAnswerClient(
        AnswerResult(
            answer="Answer.",
            citations=[RawCitation(source="S9", timestamp="00:00:01")],
        )
    )
    store = FakeVectorStore(results=[make_retrieved("m1:0", "m1", score=0.9)])

    response = _run(store, answer_client)

    # S9 does not map to any retrieved source → no citation.
    assert response.citations == []
