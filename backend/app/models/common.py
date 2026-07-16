"""Common response schemas."""

from typing import Literal

from pydantic import BaseModel


class HealthResponse(BaseModel):
    """Response body for the health endpoint."""

    status: Literal["ok"]
