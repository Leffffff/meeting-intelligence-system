"""Insights extraction tests: payload validation, retry-once, and empty fallback."""

from app.models.insights import Insights
from app.rag.insights import extract_with_retry, parse_insights_payload


def test_parses_valid_payload() -> None:
    payload = {
        "decisions": ["Ship on Friday"],
        "action_items": [{"task": "Notify client", "owner": "Mike"}],
        "key_topics": ["Launch"],
    }
    insights = parse_insights_payload(payload)

    assert insights is not None
    assert insights.decisions == ["Ship on Friday"]
    assert insights.action_items[0].owner == "Mike"
    assert insights.action_items[0].due is None


def test_rejects_non_dict_payload() -> None:
    assert parse_insights_payload(None) is None
    assert parse_insights_payload("not a dict") is None


def test_rejects_malformed_action_items() -> None:
    # action_items entry missing the required `task` field.
    payload = {"decisions": [], "action_items": [{"owner": "Mike"}], "key_topics": []}
    assert parse_insights_payload(payload) is None


def test_retry_then_success_uses_second_attempt() -> None:
    attempts: list[int] = []

    def generate() -> object | None:
        attempts.append(1)
        # Fail the first call, succeed the second.
        if len(attempts) == 1:
            return None
        return {"decisions": ["ok"], "action_items": [], "key_topics": []}

    insights = extract_with_retry(generate)

    assert len(attempts) == 2
    assert insights.decisions == ["ok"]


def test_falls_back_to_empty_after_exhausting_retries() -> None:
    calls: list[int] = []

    def generate() -> object | None:
        calls.append(1)
        # `decisions` must be a list — a string fails validation on every attempt.
        return {"decisions": "not-a-list", "action_items": [], "key_topics": []}

    insights = extract_with_retry(generate)

    # One initial call + one retry = 2 attempts, then empty.
    assert len(calls) == 2
    assert insights == Insights()
