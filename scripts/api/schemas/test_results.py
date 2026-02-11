"""TestResult Pydantic schemas."""

from datetime import datetime
from typing import Any
from uuid import UUID

from pydantic import BaseModel, ConfigDict


class TestResultResponse(BaseModel):
    """Response schema for a test result."""

    model_config = ConfigDict(from_attributes=True)

    id: UUID
    test_run_id: UUID
    test_case_id: UUID
    status: str
    scores: dict[str, Any]
    transcript: list[dict[str, Any]]
    created_at: datetime
    updated_at: datetime


class TestResultListResponse(BaseModel):
    """Response schema for a paginated list of test results."""

    items: list[TestResultResponse]
    total: int
