"""Execution request/response schemas."""

from pydantic import BaseModel, Field


class ExecuteRequest(BaseModel):
    """Request schema for agent execution."""

    message: str = Field(..., min_length=1)


class ExecuteResponse(BaseModel):
    """Response schema for agent execution."""

    response: str
