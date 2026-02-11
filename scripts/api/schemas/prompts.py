"""Prompt Pydantic schemas."""

from datetime import datetime
from typing import Any
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class PromptCreate(BaseModel):
    """Request schema for creating a prompt version."""

    agent_id: UUID
    name: str = Field(..., min_length=1, max_length=255)
    content: str
    variables: list[str] = Field(default_factory=list)


class PromptResponse(BaseModel):
    """Response schema for a prompt."""

    model_config = ConfigDict(from_attributes=True)

    id: UUID
    agent_id: UUID
    name: str
    content: str
    variables: list[str]
    version: int
    is_active: bool
    created_at: datetime
    updated_at: datetime


class PromptListResponse(BaseModel):
    """Response schema for a list of prompts."""

    items: list[PromptResponse]
    total: int


class PromptRenderRequest(BaseModel):
    """Request schema for rendering a prompt template."""

    variables: dict[str, Any] = Field(default_factory=dict)


class PromptRenderResponse(BaseModel):
    """Response schema for rendered prompt."""

    rendered: str


class PromptRollbackRequest(BaseModel):
    """Request schema for rolling back a prompt version."""

    agent_id: UUID
    name: str
    version: int
