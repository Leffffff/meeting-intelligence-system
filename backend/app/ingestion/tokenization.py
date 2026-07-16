"""Token counting used to size chunks.

What: `count_tokens` returns an integer token estimate for a string.
Why: Chunking targets ~600-900 tokens; we prefer tiktoken's accuracy but must stay
     usable offline, so we fall back to a char-based heuristic if the vocab can't load.
"""

from functools import lru_cache
from typing import Protocol


class _Encoder(Protocol):
    def encode(self, text: str) -> list[int]: ...


@lru_cache(maxsize=1)
def _get_encoder() -> _Encoder | None:
    """Load the tiktoken encoder once; return None if it cannot be initialised."""
    try:
        import tiktoken

        return tiktoken.get_encoding("cl100k_base")
    except Exception:  # noqa: BLE001 — any failure (offline, import) → heuristic fallback
        return None


def count_tokens(text: str) -> int:
    """Return an integer token count for `text` (never below 1 for non-empty input)."""
    if not text:
        return 0
    encoder = _get_encoder()
    if encoder is not None:
        return len(encoder.encode(text))
    # Heuristic: ~4 characters per token is a reasonable English approximation.
    return max(1, len(text) // 4)
