"""Graph CRUD + validate + compile endpoints."""

from typing import Any
from uuid import UUID

from fastapi import APIRouter, Depends

from scripts.api.dependencies import (
    get_graph_compiler,
    get_graph_repo,
    get_graph_validator,
)
from scripts.api.schemas.graphs import (
    GraphCreate,
    GraphResponse,
    ValidationResultResponse,
)
from scripts.storage.exceptions import EntityNotFoundError

router = APIRouter(prefix="/api/graphs", tags=["graphs"])


@router.post("", status_code=201, response_model=GraphResponse)
def create_graph(
    body: GraphCreate,
    repo: Any = Depends(get_graph_repo),
) -> Any:
    """Create a new graph."""
    return repo.create(name=body.name, agent_id=body.agent_id)


@router.get("/{graph_id}", response_model=GraphResponse)
def get_graph(
    graph_id: UUID,
    repo: Any = Depends(get_graph_repo),
) -> Any:
    """Get a graph by ID."""
    graph = repo.get_by_id(graph_id)
    if graph is None:
        raise EntityNotFoundError(f"Graph {graph_id} not found")
    return graph


@router.post("/{graph_id}/validate", response_model=ValidationResultResponse)
def validate_graph(
    graph_id: UUID,
    repo: Any = Depends(get_graph_repo),
    validator: Any = Depends(get_graph_validator),
) -> dict[str, Any]:
    """Validate a graph's structure."""
    graph = repo.get_by_id(graph_id)
    if graph is None:
        raise EntityNotFoundError(f"Graph {graph_id} not found")
    result = validator.validate(graph_id)
    return {
        "is_valid": result.is_valid,
        "errors": [
            {"error_type": e.error_type, "message": e.message} for e in result.errors
        ],
    }


@router.post("/{graph_id}/compile")
def compile_graph(
    graph_id: UUID,
    repo: Any = Depends(get_graph_repo),
    compiler: Any = Depends(get_graph_compiler),
) -> dict[str, str]:
    """Compile a validated graph."""
    graph = repo.get_by_id(graph_id)
    if graph is None:
        raise EntityNotFoundError(f"Graph {graph_id} not found")
    compiler.compile(graph_id)
    return {"status": "compiled"}
