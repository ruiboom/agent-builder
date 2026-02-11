"""TestSet CRUD endpoints."""

from typing import Any
from uuid import UUID

from fastapi import APIRouter, Depends

from scripts.api.dependencies import get_testing_repo
from scripts.api.schemas.test_sets import (
    TestSetCreate,
    TestSetListResponse,
    TestSetResponse,
    TestSetUpdate,
)
from scripts.storage.exceptions import EntityNotFoundError

router = APIRouter(prefix="/api/test-sets", tags=["test-sets"])


@router.post("", status_code=201, response_model=TestSetResponse)
def create_test_set(
    body: TestSetCreate,
    repo: Any = Depends(get_testing_repo),
) -> Any:
    """Create a new test set."""
    return repo.create(
        agent_id=body.agent_id, name=body.name, description=body.description
    )


@router.get("", response_model=TestSetListResponse)
def list_test_sets(
    limit: int | None = None,
    offset: int | None = None,
    repo: Any = Depends(get_testing_repo),
) -> dict[str, Any]:
    """List all test sets with pagination."""
    test_sets = repo.list(limit=limit, offset=offset)
    return {"items": test_sets, "total": len(test_sets)}


@router.get("/{test_set_id}", response_model=TestSetResponse)
def get_test_set(
    test_set_id: UUID,
    repo: Any = Depends(get_testing_repo),
) -> Any:
    """Get a test set by ID."""
    test_set = repo.get_by_id(test_set_id)
    if test_set is None:
        raise EntityNotFoundError(f"TestSet {test_set_id} not found")
    return test_set


@router.put("/{test_set_id}", response_model=TestSetResponse)
def update_test_set(
    test_set_id: UUID,
    body: TestSetUpdate,
    repo: Any = Depends(get_testing_repo),
) -> Any:
    """Update a test set."""
    updates = body.model_dump(exclude_none=True)
    return repo.update(test_set_id, **updates)


@router.delete("/{test_set_id}", response_model=TestSetResponse)
def delete_test_set(
    test_set_id: UUID,
    repo: Any = Depends(get_testing_repo),
) -> Any:
    """Soft-delete a test set."""
    return repo.soft_delete(test_set_id)
