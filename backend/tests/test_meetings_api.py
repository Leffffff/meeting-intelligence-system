"""Integration tests for the meetings API using a temp-dir repository (no LLM calls)."""

from collections.abc import Iterator
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.api.deps import (
    get_embedding_client,
    get_insights_extractor,
    get_meeting_repository,
    get_vector_store,
)
from app.main import create_app
from app.models.insights import ActionItem, Insights
from app.storage.meeting_repository import JsonMeetingRepository
from tests.fakes import FakeEmbeddingClient, FakeInsightsExtractor, FakeVectorStore

_INSIGHTS = Insights(
    decisions=["Postpone the launch by two weeks."],
    action_items=[ActionItem(task="Email the client", owner="Mike", due="Friday")],
    key_topics=["Launch date"],
)

SAMPLE = "\n".join(
    [
        "[00:00:03] Sarah: Welcome everyone to the planning call.",
        "[00:00:12] Mike: Thanks. Let's talk about the launch date.",
        "[00:00:25] Sarah: I think we should postpone by two weeks.",
    ]
)


@pytest.fixture
def client(tmp_path: Path) -> Iterator[TestClient]:
    app = create_app()
    repo = JsonMeetingRepository(tmp_path)
    vector_store = FakeVectorStore()
    app.dependency_overrides[get_meeting_repository] = lambda: repo
    app.dependency_overrides[get_embedding_client] = FakeEmbeddingClient
    app.dependency_overrides[get_vector_store] = lambda: vector_store
    app.dependency_overrides[get_insights_extractor] = lambda: FakeInsightsExtractor(
        _INSIGHTS
    )
    yield TestClient(app)
    app.dependency_overrides.clear()


def _upload(client: TestClient, name: str, body: str) -> object:
    return client.post(
        "/api/meetings",
        files=[("files", (name, body.encode("utf-8"), "text/plain"))],
    )


def test_upload_parses_and_returns_summary(client: TestClient) -> None:
    response = _upload(client, "planning_call.txt", SAMPLE)
    assert response.status_code == 201

    body = response.json()
    assert len(body) == 1
    meeting = body[0]
    assert meeting["title"] == "planning call"
    assert meeting["participants"] == ["Sarah", "Mike"]
    assert meeting["duration_seconds"] == 25
    assert meeting["chunk_count"] >= 1
    assert meeting["filename"] == "planning_call.txt"


def test_list_and_detail_roundtrip(client: TestClient) -> None:
    created = _upload(client, "m.txt", SAMPLE).json()[0]
    meeting_id = created["id"]

    listed = client.get("/api/meetings")
    assert listed.status_code == 200
    assert [m["id"] for m in listed.json()] == [meeting_id]

    detail = client.get(f"/api/meetings/{meeting_id}")
    assert detail.status_code == 200
    body = detail.json()
    assert body["id"] == meeting_id
    # Insights extracted during ingestion are stored and returned on detail.
    assert body["insights"]["decisions"] == ["Postpone the launch by two weeks."]
    assert body["insights"]["action_items"][0]["owner"] == "Mike"


def test_transcript_endpoint_returns_ordered_turns(client: TestClient) -> None:
    meeting_id = _upload(client, "m.txt", SAMPLE).json()[0]["id"]

    response = client.get(f"/api/meetings/{meeting_id}/transcript")
    assert response.status_code == 200
    body = response.json()
    assert body["meeting_id"] == meeting_id
    assert len(body["turns"]) == 3
    assert body["turns"][0]["speaker"] == "Sarah"
    assert body["turns"][0]["timestamp"] == "00:00:03"


def test_unstructured_upload_is_rejected(client: TestClient) -> None:
    response = _upload(client, "notes.txt", "just some freeform notes, no structure")
    assert response.status_code == 422
    body = response.json()
    assert body["success"] is False
    assert body["error"]["code"] == "validation_error"


def test_delete_then_missing_is_404(client: TestClient) -> None:
    meeting_id = _upload(client, "m.txt", SAMPLE).json()[0]["id"]

    assert client.delete(f"/api/meetings/{meeting_id}").status_code == 204
    assert client.get(f"/api/meetings/{meeting_id}").status_code == 404


def test_detail_unknown_id_is_404(client: TestClient) -> None:
    assert client.get("/api/meetings/does-not-exist").status_code == 404
