"""Anthropic answer client.

What: Calls Claude with a forced tool to produce a structured {answer, citations}.
Why: Forced tool-use yields validated structured output (robust to free-form drift) and
     is the single place we log model usage — tokens, latency, and estimated cost.
"""

import time
from typing import Any, Protocol

from pydantic import BaseModel, Field, ValidationError

from app.core.errors import UpstreamError
from app.core.logging import get_logger
from app.core.pricing import estimate_llm_cost
from app.core.usage import UsageRecorder
from app.models.chunk import RetrievedChunk
from app.models.stats import UsageRecord
from app.rag.prompts import ANSWER_TOOL, NOT_DISCUSSED, SYSTEM_PROMPT, build_user_prompt

logger = get_logger(__name__)


class RawCitation(BaseModel):
    """A citation as returned by the model, referencing a source label."""

    source: str
    timestamp: str = ""
    snippet: str = ""


class AnswerResult(BaseModel):
    """Structured answer with model-provided citations (pre source-mapping)."""

    answer: str
    citations: list[RawCitation] = Field(default_factory=list)


class AnswerClient(Protocol):
    """Produces a grounded answer from a question and retrieved chunks."""

    def answer(self, question: str, chunks: list[RetrievedChunk]) -> AnswerResult: ...


class AnthropicAnswerClient:
    """Answer client backed by the Anthropic Messages API with forced tool-use."""

    def __init__(
        self,
        api_key: str,
        model: str,
        recorder: UsageRecorder | None = None,
        max_tokens: int = 1024,
    ) -> None:
        try:
            import anthropic
        except ImportError as exc:  # pragma: no cover - dependency always present
            raise UpstreamError("anthropic SDK is not installed.") from exc
        if not api_key:
            raise UpstreamError("ANTHROPIC_API_KEY is not configured.")
        # Typed as Any: tool input_schema is an arbitrary JSON dict that doesn't fit
        # the SDK's strict overloads; runtime behaviour is correct.
        self._client: Any = anthropic.Anthropic(api_key=api_key)
        self._model = model
        self._recorder = recorder
        self._max_tokens = max_tokens

    def answer(self, question: str, chunks: list[RetrievedChunk]) -> AnswerResult:
        prompt = build_user_prompt(question, chunks)
        start = time.perf_counter()
        try:
            response = self._client.messages.create(
                model=self._model,
                max_tokens=self._max_tokens,
                system=SYSTEM_PROMPT,
                messages=[{"role": "user", "content": prompt}],
                tools=[ANSWER_TOOL],
                tool_choice={"type": "tool", "name": "provide_answer"},
            )
        except Exception as exc:  # noqa: BLE001 - map any SDK failure to UpstreamError
            raise UpstreamError(f"Answer generation failed: {exc}") from exc
        latency_ms = (time.perf_counter() - start) * 1000

        self._record(response, latency_ms)
        return _parse_answer(response)

    def _record(self, response: object, latency_ms: float) -> None:
        usage = getattr(response, "usage", None)
        input_tokens = int(getattr(usage, "input_tokens", 0) or 0)
        output_tokens = int(getattr(usage, "output_tokens", 0) or 0)
        cost = estimate_llm_cost(self._model, input_tokens, output_tokens)
        logger.info(
            "llm_call",
            kind="chat",
            model=self._model,
            input_tokens=input_tokens,
            output_tokens=output_tokens,
            latency_ms=round(latency_ms, 2),
            cost_usd=round(cost, 6),
        )
        if self._recorder is not None:
            self._recorder.record(
                UsageRecord(
                    kind="chat",
                    model=self._model,
                    input_tokens=input_tokens,
                    output_tokens=output_tokens,
                    latency_ms=latency_ms,
                    cost_usd=cost,
                )
            )


def _parse_answer(response: object) -> AnswerResult:
    """Extract the provide_answer tool call; degrade gracefully on malformed output."""
    for block in getattr(response, "content", []):
        if getattr(block, "type", None) == "tool_use":
            try:
                return AnswerResult.model_validate(block.input)
            except ValidationError as exc:
                logger.warning("answer_tool_validation_failed", error=str(exc))
                break
    logger.warning("answer_tool_missing")
    return AnswerResult(answer=NOT_DISCUSSED, citations=[])
