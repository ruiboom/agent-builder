"""Agent Pydantic schemas."""

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class AgentCreate(BaseModel):
    """Request schema for creating an agent."""

    name: str = Field(..., min_length=1, max_length=255)
    description: str | None = Field(None, max_length=1000)


class AgentUpdate(BaseModel):
    """Request schema for updating an agent."""

    name: str | None = Field(None, min_length=1, max_length=255)
    description: str | None = Field(None, max_length=1000)
    status: str | None = Field(None, max_length=50)


class AgentResponse(BaseModel):
    """Response schema for an agent."""

    model_config = ConfigDict(from_attributes=True)

    id: UUID
    name: str
    description: str | None
    status: str
    created_at: datetime
    updated_at: datetime


class AgentListResponse(BaseModel):
    """Response schema for a paginated list of agents."""

    items: list[AgentResponse]
    total: int
