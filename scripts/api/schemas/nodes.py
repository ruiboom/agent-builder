"""Node Pydantic schemas."""

from datetime import datetime
from typing import Any
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class NodeCreate(BaseModel):
    """Request schema for creating a node."""

    name: str = Field(..., min_length=1, max_length=255)
    node_type: str = Field(..., max_length=50)
    configuration: dict[str, Any] = Field(default_factory=dict)
    position_x: float | None = None
    position_y: float | None = None


class NodeUpdate(BaseModel):
    """Request schema for updating a node."""

    name: str | None = Field(None, min_length=1, max_length=255)
    node_type: str | None = Field(None, max_length=50)
    configuration: dict[str, Any] | None = None
    position_x: float | None = None
    position_y: float | None = None


class NodeResponse(BaseModel):
    """Response schema for a node."""

    model_config = ConfigDict(from_attributes=True)

    id: UUID
    graph_id: UUID
    name: str
    node_type: str
    configuration: dict[str, Any]
    position_x: float | None
    position_y: float | None
    created_at: datetime
    updated_at: datetime
