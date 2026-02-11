"""Graph Pydantic schemas."""

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class GraphCreate(BaseModel):
    """Request schema for creating a graph."""

    name: str = Field(..., min_length=1, max_length=255)
    agent_id: UUID
    description: str | None = Field(None, max_length=1000)


class GraphUpdate(BaseModel):
    """Request schema for updating a graph."""

    name: str | None = Field(None, min_length=1, max_length=255)
    description: str | None = Field(None, max_length=1000)


class GraphResponse(BaseModel):
    """Response schema for a graph."""

    model_config = ConfigDict(from_attributes=True)

    id: UUID
    name: str
    description: str | None
    agent_id: UUID
    created_at: datetime
    updated_at: datetime


class ValidationErrorResponse(BaseModel):
    """A single validation error."""

    error_type: str
    message: str
    node_ids: list[UUID] = Field(default_factory=list)


class ValidationResultResponse(BaseModel):
    """Response schema for graph validation."""

    is_valid: bool
    errors: list[ValidationErrorResponse] = Field(default_factory=list)
