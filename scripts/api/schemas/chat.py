"""Chat session Pydantic schemas."""

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field


class ChatSessionCreate(BaseModel):
    """Request schema for creating a chat session."""

    agent_id: UUID


class ChatMessageRequest(BaseModel):
    """Request schema for sending a chat message."""

    message: str = Field(..., min_length=1)


class ChatMessageResponse(BaseModel):
    """Response schema for a chat message."""

    response: str


class ChatHistoryEntry(BaseModel):
    """A single message in chat history."""

    role: str
    content: str


class ChatHistoryResponse(BaseModel):
    """Response schema for chat session history."""

    session_id: str
    agent_id: UUID
    messages: list[ChatHistoryEntry]


class ChatSessionResponse(BaseModel):
    """Response schema for a chat session."""

    session_id: str
    agent_id: UUID
    created_at: datetime
