"""In-memory usage recorder for observability.

What: Accumulates per-call usage records and computes aggregates for /api/stats.
Why: The spec requires logging every LLM call and exposing aggregate token/cost/latency
     stats; a process-local recorder is the simplest store consistent with the
     zero-infra design (swappable for a real metrics backend in production).
"""

import threading

from app.models.stats import KindAggregate, StatsResponse, UsageRecord


class UsageRecorder:
    """Thread-safe accumulator of UsageRecords with aggregate snapshots."""

    def __init__(self) -> None:
        self._records: list[UsageRecord] = []
        self._lock = threading.Lock()

    def record(self, record: UsageRecord) -> None:
        """Append a usage record."""
        with self._lock:
            self._records.append(record)

    def snapshot(self) -> StatsResponse:
        """Compute aggregate statistics over all recorded calls."""
        with self._lock:
            records = list(self._records)

        by_kind: dict[str, KindAggregate] = {}
        total_latency = 0.0
        for r in records:
            agg = by_kind.setdefault(r.kind, KindAggregate())
            by_kind[r.kind] = KindAggregate(
                calls=agg.calls + 1,
                input_tokens=agg.input_tokens + r.input_tokens,
                output_tokens=agg.output_tokens + r.output_tokens,
                cost_usd=agg.cost_usd + r.cost_usd,
                # Running sum; averaged below.
                avg_latency_ms=agg.avg_latency_ms + r.latency_ms,
            )
            total_latency += r.latency_ms

        # Convert per-kind latency sums into averages.
        for kind, agg in by_kind.items():
            calls = agg.calls or 1
            by_kind[kind] = agg.model_copy(
                update={"avg_latency_ms": round(agg.avg_latency_ms / calls, 2)}
            )

        total_calls = len(records)
        return StatsResponse(
            total_calls=total_calls,
            total_input_tokens=sum(r.input_tokens for r in records),
            total_output_tokens=sum(r.output_tokens for r in records),
            total_cost_usd=round(sum(r.cost_usd for r in records), 6),
            avg_latency_ms=round(total_latency / total_calls, 2) if total_calls else 0.0,
            by_kind=by_kind,
        )


_recorder = UsageRecorder()


def get_usage_recorder() -> UsageRecorder:
    """Return the process-wide usage recorder singleton."""
    return _recorder
