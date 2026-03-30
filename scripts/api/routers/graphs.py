"""Graph CRUD + validate + compile + template endpoints."""

from typing import Any
from uuid import UUID

from fastapi import APIRouter, Depends

from scripts.api.dependencies import (
    get_graph_compiler,
    get_graph_repo,
    get_graph_validator,
    get_template_service,
)
from scripts.api.schemas.graphs import (
    GraphCreate,
    GraphResponse,
    ValidationResultResponse,
)
from scripts.api.schemas.templates import (
    ApplyTemplateRequest,
    ApplyTemplateResponse,
)
from scripts.core.graph.template_service import TemplateService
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
            {
                "error_type": e.error_type,
                "message": e.message,
                "node_ids": [str(nid) for nid in e.node_ids],
            }
            for e in result.errors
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


@router.post(
    "/{graph_id}/apply-template",
    response_model=ApplyTemplateResponse,
)
def apply_template_to_graph(
    graph_id: UUID,
    body: ApplyTemplateRequest,
    template_service: TemplateService = Depends(get_template_service),
) -> ApplyTemplateResponse:
    """Replace a graph's nodes and edges with those from a template."""
    result = template_service.apply_template(graph_id, body.template_id)
    return ApplyTemplateResponse(
        status="applied",
        node_count=result["node_count"],
        edge_count=result["edge_count"],
    )
