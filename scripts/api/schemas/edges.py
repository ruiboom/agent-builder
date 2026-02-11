"""Edge Pydantic schemas."""

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class EdgeCreate(BaseModel):
    """Request schema for creating an edge."""

    source_node_id: UUID
    target_node_id: UUID
    edge_type: str = Field(..., max_length=50)
    condition: str | None = Field(None, max_length=1000)


class EdgeResponse(BaseModel):
    """Response schema for an edge."""

    model_config = ConfigDict(from_attributes=True)

    id: UUID
    graph_id: UUID
    source_node_id: UUID
    target_node_id: UUID
    edge_type: str
    condition: str | None
    created_at: datetime
    updated_at: datetime
