"""Embedding clients with a swappable provider.

What: A common EmbeddingClient interface plus Voyage (default) and OpenAI backends.
Why: The spec fixes voyage-3-lite but requires the interface to allow swapping to
     OpenAI embeddings via an env var; each call is timed and its usage recorded.
"""

import time
from typing import Any, Protocol

import httpx

from app.core.config import Settings
from app.core.errors import UpstreamError
from app.core.logging import get_logger
from app.core.pricing import estimate_embedding_cost
from app.core.usage import UsageRecorder
from app.models.stats import UsageRecord

logger = get_logger(__name__)

_OPENAI_EMBEDDINGS_URL = "https://api.openai.com/v1/embeddings"


class EmbeddingClient(Protocol):
    """Turns text into dense vectors. Implementations record their own usage."""

    @property
    def model(self) -> str: ...

    def embed_documents(self, texts: list[str]) -> list[list[float]]: ...

    def embed_query(self, text: str) -> list[float]: ...


class VoyageEmbeddingClient:
    """Voyage AI embeddings (voyage-3-lite by default)."""

    def __init__(
        self, api_key: str, model: str, recorder: UsageRecorder | None = None
    ) -> None:
        try:
            import voyageai
        except ImportError as exc:  # pragma: no cover - dependency always present
            raise UpstreamError("voyageai SDK is not installed.") from exc
        if not api_key:
            raise UpstreamError("VOYAGE_API_KEY is not configured.")
        self._client: Any = voyageai.Client(api_key=api_key)  # type: ignore[attr-defined]
        self._model = model
        self._recorder = recorder

    @property
    def model(self) -> str:
        return self._model

    def _embed(self, texts: list[str], input_type: str) -> list[list[float]]:
        start = time.perf_counter()
        try:
            result = self._client.embed(
                texts, model=self._model, input_type=input_type
            )
        except Exception as exc:  # noqa: BLE001 - map any SDK failure to UpstreamError
            raise UpstreamError(f"Embedding request failed: {exc}") from exc
        latency_ms = (time.perf_counter() - start) * 1000
        tokens = int(getattr(result, "total_tokens", 0) or 0)
        self._record(tokens, latency_ms)
        return [list(vector) for vector in result.embeddings]

    def _record(self, tokens: int, latency_ms: float) -> None:
        cost = estimate_embedding_cost(self._model, tokens)
        logger.info(
            "embedding_call",
            provider="voyage",
            model=self._model,
            tokens=tokens,
            latency_ms=round(latency_ms, 2),
            cost_usd=round(cost, 6),
        )
        if self._recorder is not None:
            self._recorder.record(
                UsageRecord(
                    kind="embedding",
                    model=self._model,
                    input_tokens=tokens,
                    output_tokens=0,
                    latency_ms=latency_ms,
                    cost_usd=cost,
                )
            )

    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        return self._embed(texts, "document") if texts else []

    def embed_query(self, text: str) -> list[float]:
        return self._embed([text], "query")[0]


class OpenAIEmbeddingClient:
    """OpenAI embeddings via a direct HTTP call (no extra SDK dependency)."""

    def __init__(
        self, api_key: str, model: str, recorder: UsageRecorder | None = None
    ) -> None:
        if not api_key:
            raise UpstreamError("OPENAI_API_KEY is not configured.")
        self._api_key = api_key
        self._model = model
        self._recorder = recorder

    @property
    def model(self) -> str:
        return self._model

    def _embed(self, texts: list[str]) -> list[list[float]]:
        start = time.perf_counter()
        try:
            response = httpx.post(
                _OPENAI_EMBEDDINGS_URL,
                headers={"Authorization": f"Bearer {self._api_key}"},
                json={"input": texts, "model": self._model},
                timeout=30.0,
            )
            response.raise_for_status()
            payload = response.json()
        except Exception as exc:  # noqa: BLE001 - map any failure to UpstreamError
            raise UpstreamError(f"OpenAI embedding request failed: {exc}") from exc
        latency_ms = (time.perf_counter() - start) * 1000
        tokens = int(payload.get("usage", {}).get("total_tokens", 0))
        self._record(tokens, latency_ms)
        return [item["embedding"] for item in payload["data"]]

    def _record(self, tokens: int, latency_ms: float) -> None:
        cost = estimate_embedding_cost(self._model, tokens)
        logger.info(
            "embedding_call",
            provider="openai",
            model=self._model,
            tokens=tokens,
            latency_ms=round(latency_ms, 2),
            cost_usd=round(cost, 6),
        )
        if self._recorder is not None:
            self._recorder.record(
                UsageRecord(
                    kind="embedding",
                    model=self._model,
                    input_tokens=tokens,
                    output_tokens=0,
                    latency_ms=latency_ms,
                    cost_usd=cost,
                )
            )

    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        return self._embed(texts) if texts else []

    def embed_query(self, text: str) -> list[float]:
        return self._embed([text])[0]


def create_embedding_client(
    settings: Settings, recorder: UsageRecorder | None = None
) -> EmbeddingClient:
    """Build the configured embedding client (voyage default, openai fallback)."""
    if settings.embedding_provider == "openai":
        return OpenAIEmbeddingClient(
            settings.openai_api_key, settings.openai_embedding_model, recorder
        )
    return VoyageEmbeddingClient(
        settings.voyage_api_key, settings.voyage_model, recorder
    )
