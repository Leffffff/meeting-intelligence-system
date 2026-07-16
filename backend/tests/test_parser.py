"""Parser tests: every supported timestamp/speaker variant plus the rejection path."""

import pytest

from app.core.errors import ValidationError
from app.ingestion.parser import parse_transcript


def test_bracketed_hms_and_mmss_variants() -> None:
    raw = "\n".join(
        [
            "[00:03:15] Sarah: I think we should postpone the launch.",
            "[03:22] Mike: Agreed, but we need to tell the client this week.",
        ]
    )
    result = parse_transcript(raw)

    assert [t.speaker for t in result.turns] == ["Sarah", "Mike"]
    # MM:SS is normalised to HH:MM:SS.
    assert result.turns[0].timestamp == "00:03:15"
    assert result.turns[1].timestamp == "00:03:22"
    assert result.participants == ["Sarah", "Mike"]
    assert result.duration_seconds == 202  # 3*60 + 22


def test_speaker_paren_timestamp_variant() -> None:
    raw = "Sarah (00:03): Let's begin.\nMike (01:10): Sounds good."
    result = parse_transcript(raw)

    assert result.turns[0].timestamp == "00:00:03"
    assert result.turns[1].timestamp == "00:01:10"
    assert result.turns[1].seconds == 70


def test_bare_timestamp_variant() -> None:
    raw = "00:00:05 Dana: Kickoff.\n00:00:40 Dana: Next item."
    result = parse_transcript(raw)

    assert [t.speaker for t in result.turns] == ["Dana", "Dana"]
    assert result.participants == ["Dana"]  # de-duplicated
    assert result.duration_seconds == 40


def test_multiline_turn_continuation() -> None:
    raw = "\n".join(
        [
            "[00:00:01] Sarah: First sentence.",
            "Second sentence on a new line.",
            "[00:00:09] Mike: Reply.",
        ]
    )
    result = parse_transcript(raw)

    assert len(result.turns) == 2
    assert result.turns[0].text == "First sentence. Second sentence on a new line."


def test_rejects_unstructured_text() -> None:
    raw = "Just some notes without any speaker or timestamp structure.\nAnother line."
    with pytest.raises(ValidationError):
        parse_transcript(raw)


def test_rejects_empty_input() -> None:
    with pytest.raises(ValidationError):
        parse_transcript("")
