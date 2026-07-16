"""Schemas for usage tracking and the /api/stats endpoint."""

from typing import Literal

from pydantic import BaseModel, Field

UsageKind = Literal["chat", "insights", "embedding"]


class UsageRecord(BaseModel):
    """A single recorded LLM or embedding call."""

    kind: UsageKind
    model: str
    input_tokens: int = Field(ge=0)
    output_tokens: int = Field(ge=0)
    latency_ms: float = Field(ge=0)
    cost_usd: float = Field(ge=0)


class KindAggregate(BaseModel):
    """Aggregate usage for one kind of call."""

    calls: int = 0
    input_tokens: int = 0
    output_tokens: int = 0
    cost_usd: float = 0.0
    avg_latency_ms: float = 0.0


class StatsResponse(BaseModel):
    """Aggregate usage exposed by GET /api/stats."""

    total_calls: int
    total_input_tokens: int
    total_output_tokens: int
    total_cost_usd: float
    avg_latency_ms: float
    by_kind: dict[str, KindAggregate]
