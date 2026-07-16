"""Integration tests for POST /api/chat using fakes (no real LLM/embedding calls)."""

from collections.abc import Iterator

import pytest
from fastapi.testclient import TestClient

from app.api.deps import (
    get_answer_client,
    get_embedding_client,
    get_vector_store,
)
from app.main import create_app
from app.rag.llm import AnswerResult, RawCitation
from tests.fakes import (
    FakeAnswerClient,
    FakeEmbeddingClient,
    FakeVectorStore,
    make_retrieved,
)

_ANSWER = AnswerResult(
    answer="They agreed to postpone [Planning Call @ 00:00:15].",
    citations=[RawCitation(source="S1", timestamp="00:00:15", snippet="postpone")],
)


def _client(vector_store: FakeVectorStore, answer: AnswerResult) -> TestClient:
    app = create_app()
    app.dependency_overrides[get_embedding_client] = FakeEmbeddingClient
    app.dependency_overrides[get_vector_store] = lambda: vector_store
    app.dependency_overrides[get_answer_client] = lambda: FakeAnswerClient(answer)
    return TestClient(app)


@pytest.fixture
def hit_client() -> Iterator[TestClient]:
    store = FakeVectorStore(results=[make_retrieved("m1:0", "m1", score=0.9)])
    client = _client(store, _ANSWER)
    yield client
    client.app.dependency_overrides.clear()  # type: ignore[attr-defined]


def test_chat_returns_answer_and_citations(hit_client: TestClient) -> None:
    response = hit_client.post("/api/chat", json={"question": "What was decided?"})
    assert response.status_code == 200
    body = response.json()
    assert "postpone" in body["answer"]
    assert body["citations"][0]["chunk_id"] == "m1:0"
    assert body["citations"][0]["timestamp"] == "00:00:15"


def test_chat_empty_retrieval_is_not_discussed() -> None:
    client = _client(FakeVectorStore(results=[]), _ANSWER)
    response = client.post("/api/chat", json={"question": "Anything on budget?"})
    assert response.status_code == 200
    assert "not discussed" in response.json()["answer"].lower()
    client.app.dependency_overrides.clear()  # type: ignore[attr-defined]


def test_chat_rejects_overlong_question() -> None:
    client = _client(FakeVectorStore(results=[]), _ANSWER)
    response = client.post("/api/chat", json={"question": "x" * 2001})
    assert response.status_code == 400
    assert response.json()["error"]["code"] == "guardrail_violation"
    client.app.dependency_overrides.clear()  # type: ignore[attr-defined]


def test_chat_rejects_empty_question() -> None:
    client = _client(FakeVectorStore(results=[]), _ANSWER)
    response = client.post("/api/chat", json={"question": ""})
    # Pydantic min_length=1 → 422 validation error.
    assert response.status_code == 422
    client.app.dependency_overrides.clear()  # type: ignore[attr-defined]
