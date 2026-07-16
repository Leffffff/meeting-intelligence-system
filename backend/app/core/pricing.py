"""Cost estimation for LLM and embedding calls.

What: Convert token counts into an estimated USD cost per model.
Why: The spec requires logging estimated cost on every LLM call; centralising the
     rate table keeps those estimates consistent and easy to update.

Rates are USD per 1M tokens and are configurable here; verify against current
provider pricing before relying on the figures for billing.
"""

# (input_per_1m, output_per_1m)
LLM_PRICING: dict[str, tuple[float, float]] = {
    "claude-sonnet-4-6": (3.0, 15.0),
}

# USD per 1M tokens (embeddings are input-only).
EMBEDDING_PRICING: dict[str, float] = {
    "voyage-3-lite": 0.02,
    "text-embedding-3-small": 0.02,
}


def estimate_llm_cost(model: str, input_tokens: int, output_tokens: int) -> float:
    """Estimate the USD cost of one LLM call; unknown models cost 0.0."""
    input_rate, output_rate = LLM_PRICING.get(model, (0.0, 0.0))
    return (input_tokens / 1_000_000) * input_rate + (
        output_tokens / 1_000_000
    ) * output_rate


def estimate_embedding_cost(model: str, tokens: int) -> float:
    """Estimate the USD cost of one embedding call; unknown models cost 0.0."""
    rate = EMBEDDING_PRICING.get(model, 0.0)
    return (tokens / 1_000_000) * rate
