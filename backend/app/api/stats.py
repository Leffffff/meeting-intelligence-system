"""Stats router: aggregate token/cost/latency usage."""

from fastapi import APIRouter, Depends

from app.api.deps import get_recorder
from app.core.usage import UsageRecorder
from app.models.stats import StatsResponse

router = APIRouter(tags=["stats"])


@router.get("/stats", response_model=StatsResponse)
async def stats(
    recorder: UsageRecorder = Depends(get_recorder),
) -> StatsResponse:
    """Return aggregate LLM + embedding usage recorded this process lifetime."""
    return recorder.snapshot()
