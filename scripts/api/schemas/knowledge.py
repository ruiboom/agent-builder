"""Knowledge base and document Pydantic schemas."""

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class KnowledgeBaseCreate(BaseModel):
    """Request schema for creating a knowledge base."""

    name: str = Field(..., min_length=1, max_length=255)
    agent_id: UUID
    description: str | None = Field(None, max_length=1000)


class KnowledgeBaseResponse(BaseModel):
    """Response schema for a knowledge base."""

    model_config = ConfigDict(from_attributes=True)

    id: UUID
    name: str
    description: str | None
    agent_id: UUID
    created_at: datetime
    updated_at: datetime


class DocumentCreate(BaseModel):
    """Request schema for creating a document."""

    name: str = Field(..., min_length=1, max_length=255)
    source: str = Field(..., max_length=1000)


class KnowledgeBaseListResponse(BaseModel):
    """Response schema for a list of knowledge bases."""

    items: list[KnowledgeBaseResponse]
    total: int


class DocumentResponse(BaseModel):
    """Response schema for a document."""

    model_config = ConfigDict(from_attributes=True)

    id: UUID
    knowledge_base_id: UUID
    name: str
    source: str
    status: str
    created_at: datetime
    updated_at: datetime


class DocumentListResponse(BaseModel):
    """Response schema for a list of documents."""

    items: list[DocumentResponse]
    total: int
