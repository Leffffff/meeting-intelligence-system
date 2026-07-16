"""Stats endpoint test using an isolated usage recorder."""

from fastapi.testclient import TestClient

from app.api.deps import get_recorder
from app.core.usage import UsageRecorder
from app.main import create_app
from app.models.stats import UsageRecord


def test_stats_aggregates_recorded_usage() -> None:
    recorder = UsageRecorder()
    recorder.record(
        UsageRecord(
            kind="chat",
            model="claude-sonnet-4-6",
            input_tokens=100,
            output_tokens=50,
            latency_ms=200.0,
            cost_usd=0.001,
        )
    )
    recorder.record(
        UsageRecord(
            kind="embedding",
            model="voyage-3-lite",
            input_tokens=80,
            output_tokens=0,
            latency_ms=40.0,
            cost_usd=0.0,
        )
    )

    app = create_app()
    app.dependency_overrides[get_recorder] = lambda: recorder
    client = TestClient(app)

    response = client.get("/api/stats")
    assert response.status_code == 200
    body = response.json()
    assert body["total_calls"] == 2
    assert body["total_input_tokens"] == 180
    assert body["total_output_tokens"] == 50
    assert body["by_kind"]["chat"]["calls"] == 1
    assert body["by_kind"]["embedding"]["input_tokens"] == 80

    app.dependency_overrides.clear()


def test_stats_empty_by_default() -> None:
    app = create_app()
    app.dependency_overrides[get_recorder] = UsageRecorder
    client = TestClient(app)

    response = client.get("/api/stats")
    assert response.status_code == 200
    assert response.json()["total_calls"] == 0

    app.dependency_overrides.clear()
