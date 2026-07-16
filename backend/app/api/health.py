"""Health check router."""

from fastapi import APIRouter

from app.models.common import HealthResponse

router = APIRouter(tags=["health"])


@router.get("/health", response_model=HealthResponse)
async def health() -> HealthResponse:
    """Liveness probe used by docker-compose and uptime checks."""
    return HealthResponse(status="ok")
