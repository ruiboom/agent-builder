"""PythonFunction Pydantic schemas."""

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class PythonFunctionCreate(BaseModel):
    """Request schema for creating a Python function version."""

    agent_id: UUID
    name: str = Field(..., min_length=1, max_length=255)
    code: str
    description: str | None = None


class PythonFunctionResponse(BaseModel):
    """Response schema for a Python function."""

    model_config = ConfigDict(from_attributes=True)

    id: UUID
    agent_id: UUID
    name: str
    code: str
    description: str | None
    version: int
    is_active: bool
    created_at: datetime
    updated_at: datetime


class PythonFunctionListResponse(BaseModel):
    """Response schema for a list of Python functions."""

    items: list[PythonFunctionResponse]
    total: int


class PythonFunctionRollbackRequest(BaseModel):
    """Request schema for rolling back a function version."""

    agent_id: UUID
    name: str
    version: int


class PythonFunctionValidateRequest(BaseModel):
    """Request schema for validating function syntax."""

    code: str


class PythonFunctionValidateResponse(BaseModel):
    """Response schema for validation result."""

    is_valid: bool
    errors: list[str]
