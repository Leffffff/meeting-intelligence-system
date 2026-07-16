"""Transcript parser.

What: Turn raw transcript text into ordered `ParsedTurn`s + derived metadata.
Why: Retrieval and chunking need a normalised structure regardless of the many
     speaker/timestamp formats real transcripts use; unstructured files are rejected early.
"""

import re
from collections.abc import Iterable

from app.core.errors import ValidationError
from app.ingestion.tokenization import count_tokens
from app.models.transcript import ParsedTranscript, ParsedTurn

# A timestamp is MM:SS or HH:MM:SS.
_TS = r"(?P<ts>\d{1,2}:\d{2}(?::\d{2})?)"
# A speaker starts with a letter and never contains ':' or '(' (kept short to avoid
# swallowing sentence text).
_SPEAKER = r"(?P<speaker>[A-Za-z][^:(\n]{0,58}?)"

# Ordered by specificity. Each pattern captures ts, speaker, and the turn's text.
_TURN_PATTERNS: tuple[re.Pattern[str], ...] = (
    # [00:03:15] Sarah: text
    re.compile(rf"^\s*\[{_TS}\]\s*{_SPEAKER}\s*:\s*(?P<text>.*)$"),
    # Sarah (00:03): text
    re.compile(rf"^\s*{_SPEAKER}\s*\(\s*{_TS}\s*\)\s*:\s*(?P<text>.*)$"),
    # 00:03:15 Sarah: text   (bare, no brackets)
    re.compile(rf"^\s*{_TS}\s+{_SPEAKER}\s*:\s*(?P<text>.*)$"),
)


def _to_seconds(timestamp: str) -> int:
    """Convert MM:SS or HH:MM:SS into total seconds."""
    parts = [int(p) for p in timestamp.split(":")]
    if len(parts) == 2:
        minutes, seconds = parts
        return minutes * 60 + seconds
    hours, minutes, seconds = parts
    return hours * 3600 + minutes * 60 + seconds


def _to_hms(total_seconds: int) -> str:
    """Render total seconds as a canonical HH:MM:SS string."""
    hours, remainder = divmod(total_seconds, 3600)
    minutes, seconds = divmod(remainder, 60)
    return f"{hours:02d}:{minutes:02d}:{seconds:02d}"


def _match_turn_header(line: str) -> tuple[str, str, str] | None:
    """Return (normalised_ts, speaker, text) if the line starts a new turn, else None."""
    for pattern in _TURN_PATTERNS:
        match = pattern.match(line)
        if match:
            ts = _to_hms(_to_seconds(match.group("ts")))
            speaker = match.group("speaker").strip()
            text = match.group("text").strip()
            return ts, speaker, text
    return None


def _finalize_turn(
    speaker: str, timestamp: str, seconds: int, text_lines: list[str]
) -> ParsedTurn:
    """Build a ParsedTurn, rendering its canonical line and token count."""
    text = " ".join(part for part in text_lines if part).strip()
    line = f"[{timestamp}] {speaker}: {text}"
    return ParsedTurn(
        speaker=speaker,
        timestamp=timestamp,
        seconds=seconds,
        text=text,
        line=line,
        token_count=count_tokens(line),
    )


def parse_transcript(raw: str) -> ParsedTranscript:
    """Parse transcript text into ordered turns and derived metadata.

    Lines that do not start a new turn are treated as continuation text of the
    current turn (multi-line turns). Raises ValidationError if no turn is detected.
    """
    turns: list[ParsedTurn] = []

    current: tuple[str, str, int] | None = None  # (speaker, ts, seconds)
    buffer: list[str] = []

    def flush() -> None:
        if current is not None:
            turns.append(_finalize_turn(current[0], current[1], current[2], buffer))

    for raw_line in raw.splitlines():
        header = _match_turn_header(raw_line)
        if header is not None:
            flush()
            ts, speaker, text = header
            current = (speaker, ts, _to_seconds(ts))
            buffer = [text]
        elif current is not None and raw_line.strip():
            buffer.append(raw_line.strip())
        # else: preamble/blank line before any turn — ignored.

    flush()

    if not turns:
        raise ValidationError(
            "No speaker/timestamp structure detected. Expected lines like "
            "'[00:03:15] Sarah: ...' or 'Sarah (00:03): ...'."
        )

    participants = _unique_in_order(turn.speaker for turn in turns)
    duration = turns[-1].seconds
    return ParsedTranscript(
        turns=turns, participants=participants, duration_seconds=duration
    )


def _unique_in_order(values: Iterable[str]) -> list[str]:
    """Return unique strings preserving first-seen order."""
    seen: set[str] = set()
    result: list[str] = []
    for value in values:
        if value not in seen:
            seen.add(value)
            result.append(value)
    return result
