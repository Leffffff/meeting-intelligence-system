"""Structured insights extracted from a meeting."""

from pydantic import BaseModel, Field


class ActionItem(BaseModel):
    """A task assigned during the meeting; owner/due are optional if not mentioned."""

    task: str
    owner: str | None = None
    due: str | None = None


class Insights(BaseModel):
    """The extraction result stored alongside a meeting."""

    decisions: list[str] = Field(default_factory=list)
    action_items: list[ActionItem] = Field(default_factory=list)
    key_topics: list[str] = Field(default_factory=list)
