"""TestRun Pydantic schemas."""

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class TestRunCreate(BaseModel):
    """Request schema for starting a test run."""

    test_set_id: UUID
    agent_id: UUID
    evaluator_names: list[str] = Field(..., min_length=1)


class TestRunResponse(BaseModel):
    """Response schema for a test run."""

    model_config = ConfigDict(from_attributes=True)

    id: UUID
    test_set_id: UUID
    agent_id: UUID
    status: str
    started_at: datetime | None
    completed_at: datetime | None
    created_at: datetime
    updated_at: datetime


class TestRunListResponse(BaseModel):
    """Response schema for a paginated list of test runs."""

    items: list[TestRunResponse]
    total: int


class CompareRequest(BaseModel):
    """Request schema for comparing two test runs."""

    baseline_run_id: UUID
    current_run_id: UUID
    thresholds: dict[str, float] | None = None


class CaseComparisonResponse(BaseModel):
    """Response schema for a single case comparison."""

    test_case_id: UUID
    score_diffs: dict[str, float]
    regressions: list[str]


class ComparisonResultResponse(BaseModel):
    """Response schema for a run comparison result."""

    baseline_run_id: UUID
    current_run_id: UUID
    cases: list[CaseComparisonResponse]
    total_regressions: int
