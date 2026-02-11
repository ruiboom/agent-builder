"""TestResult endpoints."""

from typing import Any
from uuid import UUID

from fastapi import APIRouter, Depends

from scripts.api.dependencies import get_test_result_repo, get_test_run_repo
from scripts.api.schemas.test_results import (
    TestResultListResponse,
    TestResultResponse,
)
from scripts.storage.exceptions import EntityNotFoundError

router = APIRouter(tags=["test-results"])


@router.get(
    "/api/test-runs/{run_id}/results",
    response_model=TestResultListResponse,
)
def list_test_results(
    run_id: UUID,
    test_run_repo: Any = Depends(get_test_run_repo),
    test_result_repo: Any = Depends(get_test_result_repo),
) -> dict[str, Any]:
    """List test results for a run."""
    run = test_run_repo.get_by_id(run_id)
    if run is None:
        raise EntityNotFoundError(f"TestRun {run_id} not found")
    results = test_result_repo.list_by_run_id(run_id)
    return {"items": results, "total": len(results)}


@router.get(
    "/api/test-results/{result_id}",
    response_model=TestResultResponse,
)
def get_test_result(
    result_id: UUID,
    repo: Any = Depends(get_test_result_repo),
) -> Any:
    """Get a test result by ID."""
    result = repo.get_by_id(result_id)
    if result is None:
        raise EntityNotFoundError(f"TestResult {result_id} not found")
    return result
