"""TestCase Pydantic schemas."""

from datetime import datetime
from typing import Any
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class TestCaseCreate(BaseModel):
    """Request schema for creating a test case."""

    name: str = Field(..., min_length=1, max_length=255)
    turns: list[dict[str, Any]]


class TestCaseUpdate(BaseModel):
    """Request schema for updating a test case."""

    name: str | None = Field(None, min_length=1, max_length=255)
    turns: list[dict[str, Any]] | None = None


class TestCaseResponse(BaseModel):
    """Response schema for a test case."""

    model_config = ConfigDict(from_attributes=True)

    id: UUID
    test_set_id: UUID
    name: str
    turns: list[dict[str, Any]]
    created_at: datetime
    updated_at: datetime


class TestCaseListResponse(BaseModel):
    """Response schema for a paginated list of test cases."""

    items: list[TestCaseResponse]
    total: int


class PersonaSchema(BaseModel):
    """Schema for a persona in test generation requests."""

    name: str = Field(..., min_length=1, max_length=255)
    traits: list[str]
    style: str = Field(..., min_length=1)


class GenerateRequest(BaseModel):
    """Request schema for generating test cases."""

    template: str = Field(..., min_length=1)
    personas: list[PersonaSchema] = Field(..., min_length=1)


class GenerateResponse(BaseModel):
    """Response schema for generated test cases."""

    items: list[TestCaseResponse]
    total: int
