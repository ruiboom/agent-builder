"""TestCase CRUD + generation endpoints."""

from typing import Any
from uuid import UUID

from fastapi import APIRouter, Depends

from scripts.api.dependencies import (
    get_test_case_repo,
    get_test_set_generator,
    get_testing_repo,
)
from scripts.api.schemas.test_cases import (
    GenerateRequest,
    GenerateResponse,
    TestCaseCreate,
    TestCaseListResponse,
    TestCaseResponse,
    TestCaseUpdate,
)
from scripts.core.testing.types import Persona
from scripts.storage.exceptions import EntityNotFoundError

router = APIRouter(tags=["test-cases"])


@router.post(
    "/api/test-sets/{test_set_id}/test-cases",
    status_code=201,
    response_model=TestCaseResponse,
)
def create_test_case(
    test_set_id: UUID,
    body: TestCaseCreate,
    testing_repo: Any = Depends(get_testing_repo),
    test_case_repo: Any = Depends(get_test_case_repo),
) -> Any:
    """Create a new test case in a test set."""
    test_set = testing_repo.get_by_id(test_set_id)
    if test_set is None:
        raise EntityNotFoundError(f"TestSet {test_set_id} not found")
    return test_case_repo.create(
        test_set_id=test_set_id, name=body.name, turns=body.turns
    )


@router.get(
    "/api/test-sets/{test_set_id}/test-cases",
    response_model=TestCaseListResponse,
)
def list_test_cases(
    test_set_id: UUID,
    limit: int | None = None,
    offset: int | None = None,
    testing_repo: Any = Depends(get_testing_repo),
) -> dict[str, Any]:
    """List test cases in a test set."""
    test_set = testing_repo.get_by_id(test_set_id)
    if test_set is None:
        raise EntityNotFoundError(f"TestSet {test_set_id} not found")
    cases = list(test_set.test_cases)
    if offset:
        cases = cases[offset:]
    if limit:
        cases = cases[:limit]
    return {"items": cases, "total": len(cases)}


@router.get("/api/test-cases/{test_case_id}", response_model=TestCaseResponse)
def get_test_case(
    test_case_id: UUID,
    repo: Any = Depends(get_test_case_repo),
) -> Any:
    """Get a test case by ID."""
    test_case = repo.get_by_id(test_case_id)
    if test_case is None:
        raise EntityNotFoundError(f"TestCase {test_case_id} not found")
    return test_case


@router.put("/api/test-cases/{test_case_id}", response_model=TestCaseResponse)
def update_test_case(
    test_case_id: UUID,
    body: TestCaseUpdate,
    repo: Any = Depends(get_test_case_repo),
) -> Any:
    """Update a test case."""
    updates = body.model_dump(exclude_none=True)
    return repo.update(test_case_id, **updates)


@router.delete("/api/test-cases/{test_case_id}", response_model=TestCaseResponse)
def delete_test_case(
    test_case_id: UUID,
    repo: Any = Depends(get_test_case_repo),
) -> Any:
    """Soft-delete a test case."""
    return repo.soft_delete(test_case_id)


@router.post(
    "/api/test-sets/{test_set_id}/generate",
    status_code=201,
    response_model=GenerateResponse,
)
def generate_test_cases(
    test_set_id: UUID,
    body: GenerateRequest,
    testing_repo: Any = Depends(get_testing_repo),
    generator: Any = Depends(get_test_set_generator),
) -> dict[str, Any]:
    """Generate test cases from a template and personas."""
    test_set = testing_repo.get_by_id(test_set_id)
    if test_set is None:
        raise EntityNotFoundError(f"TestSet {test_set_id} not found")

    personas = [
        Persona(name=p.name, traits=p.traits, style=p.style) for p in body.personas
    ]
    cases = generator.generate(
        test_set_id=test_set_id,
        template=body.template,
        personas=personas,
    )
    return {"items": cases, "total": len(cases)}
