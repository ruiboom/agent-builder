"""TestSet Pydantic schemas."""

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class TestSetCreate(BaseModel):
    """Request schema for creating a test set."""

    agent_id: UUID
    name: str = Field(..., min_length=1, max_length=255)
    description: str | None = Field(None, max_length=1000)


class TestSetUpdate(BaseModel):
    """Request schema for updating a test set."""

    name: str | None = Field(None, min_length=1, max_length=255)
    description: str | None = Field(None, max_length=1000)


class TestSetResponse(BaseModel):
    """Response schema for a test set."""

    model_config = ConfigDict(from_attributes=True)

    id: UUID
    agent_id: UUID
    name: str
    description: str | None
    created_at: datetime
    updated_at: datetime


class TestSetListResponse(BaseModel):
    """Response schema for a paginated list of test sets."""

    items: list[TestSetResponse]
    total: int
