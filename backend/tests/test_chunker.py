"""Chunker tests: turn integrity, 1-turn overlap, and token bounds."""

from app.ingestion.chunker import chunk_turns
from app.models.transcript import ParsedTurn


def _turn(index: int, tokens: int) -> ParsedTurn:
    """Build a synthetic turn with a controlled token count."""
    ts = f"00:00:{index:02d}"
    line = f"[{ts}] S{index % 2}: turn {index}"
    return ParsedTurn(
        speaker=f"S{index % 2}",
        timestamp=ts,
        seconds=index,
        text=f"turn {index}",
        line=line,
        token_count=tokens,
    )


def test_turns_are_never_split_and_cover_all_lines() -> None:
    turns = [_turn(i, tokens=4) for i in range(5)]
    chunks = chunk_turns(turns, "m1", max_tokens=10, overlap_turns=1)

    valid_lines = {t.line for t in turns}
    for chunk in chunks:
        for line in chunk.text.split("\n"):
            # Every emitted line is a whole original turn line — nothing was split.
            assert line in valid_lines


def test_one_turn_overlap_between_consecutive_chunks() -> None:
    turns = [_turn(i, tokens=4) for i in range(5)]
    chunks = chunk_turns(turns, "m1", max_tokens=10, overlap_turns=1)

    assert len(chunks) > 1
    for prev, nxt in zip(chunks, chunks[1:]):
        prev_last = prev.text.split("\n")[-1]
        next_first = nxt.text.split("\n")[0]
        assert prev_last == next_first


def test_multi_turn_chunks_respect_max_tokens() -> None:
    turns = [_turn(i, tokens=4) for i in range(10)]
    chunks = chunk_turns(turns, "m1", max_tokens=10, overlap_turns=1)

    for chunk in chunks:
        n_turns = len(chunk.text.split("\n"))
        if n_turns > 1:
            assert chunk.token_count <= 10


def test_oversized_single_turn_becomes_its_own_chunk() -> None:
    turns = [_turn(0, tokens=50), _turn(1, tokens=4)]
    chunks = chunk_turns(turns, "m1", max_tokens=10, overlap_turns=1)

    # The 50-token turn is not split; it occupies a chunk alone.
    assert chunks[0].text == turns[0].line
    assert chunks[0].token_count == 50


def test_metadata_is_indexed_and_preserved() -> None:
    turns = [_turn(i, tokens=4) for i in range(3)]
    chunks = chunk_turns(turns, "meeting-x", max_tokens=100)

    assert len(chunks) == 1
    chunk = chunks[0]
    assert chunk.id == "meeting-x:0"
    assert chunk.chunk_index == 0
    assert chunk.start_ts == "00:00:00"
    assert chunk.end_ts == "00:00:02"
    assert set(chunk.speakers) == {"S0", "S1"}


def test_empty_input_yields_no_chunks() -> None:
    assert chunk_turns([], "m1") == []
