"""PythonFunction CRUD + activate + rollback + validate endpoints."""

from typing import Any
from uuid import UUID

from fastapi import APIRouter, Depends

from scripts.api.dependencies import (
    get_python_function_repo,
    get_python_function_service,
)
from scripts.api.schemas.python_functions import (
    PythonFunctionCreate,
    PythonFunctionListResponse,
    PythonFunctionResponse,
    PythonFunctionRollbackRequest,
    PythonFunctionValidateRequest,
    PythonFunctionValidateResponse,
)
from scripts.storage.exceptions import EntityNotFoundError

router = APIRouter(prefix="/api/python-functions", tags=["python_functions"])


@router.get("", response_model=PythonFunctionListResponse)
def list_python_functions(
    agent_id: UUID,
    repo: Any = Depends(get_python_function_repo),
) -> dict[str, Any]:
    """List Python functions filtered by agent_id."""
    fns = repo.list_by_agent_id(agent_id)
    return {"items": fns, "total": len(fns)}


@router.post("", status_code=201, response_model=PythonFunctionResponse)
def create_python_function(
    body: PythonFunctionCreate,
    service: Any = Depends(get_python_function_service),
) -> Any:
    """Create a new Python function version."""
    return service.create_version(
        agent_id=body.agent_id,
        name=body.name,
        code=body.code,
        description=body.description,
    )


@router.get("/{function_id}", response_model=PythonFunctionResponse)
def get_python_function(
    function_id: UUID,
    repo: Any = Depends(get_python_function_repo),
) -> Any:
    """Get a Python function by ID."""
    fn = repo.get_by_id(function_id)
    if fn is None:
        raise EntityNotFoundError(f"PythonFunction {function_id} not found")
    return fn


@router.post("/{function_id}/activate", response_model=PythonFunctionResponse)
def activate_python_function(
    function_id: UUID,
    service: Any = Depends(get_python_function_service),
) -> Any:
    """Activate a Python function version."""
    return service.activate(function_id)


@router.post("/rollback", response_model=PythonFunctionResponse)
def rollback_python_function(
    body: PythonFunctionRollbackRequest,
    service: Any = Depends(get_python_function_service),
) -> Any:
    """Rollback to a specific function version."""
    return service.rollback(
        agent_id=body.agent_id,
        name=body.name,
        version=body.version,
    )


@router.post("/validate", response_model=PythonFunctionValidateResponse)
def validate_python_function(
    body: PythonFunctionValidateRequest,
    service: Any = Depends(get_python_function_service),
) -> dict[str, Any]:
    """Validate Python function syntax without saving."""
    errors = service.validate_syntax(body.code)
    return {"is_valid": len(errors) == 0, "errors": errors}
