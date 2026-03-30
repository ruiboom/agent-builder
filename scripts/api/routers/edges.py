"""Edge CRUD endpoints."""

from typing import Any
from uuid import UUID

from fastapi import APIRouter, Depends

from scripts.api.dependencies import get_edge_repo
from scripts.api.schemas.edges import EdgeCreate, EdgeResponse
from scripts.storage.exceptions import EntityNotFoundError

router = APIRouter(tags=["edges"])


@router.post(
    "/api/graphs/{graph_id}/edges",
    status_code=201,
    response_model=EdgeResponse,
)
def create_edge(
    graph_id: UUID,
    body: EdgeCreate,
    repo: Any = Depends(get_edge_repo),
) -> Any:
    """Create a new edge in a graph."""
    return repo.create(
        graph_id=graph_id,
        source_node_id=body.source_node_id,
        target_node_id=body.target_node_id,
        edge_type=body.edge_type,
    )


@router.get(
    "/api/graphs/{graph_id}/edges",
    response_model=list[EdgeResponse],
)
def list_edges(
    graph_id: UUID,
    repo: Any = Depends(get_edge_repo),
) -> Any:
    """List all edges for a graph."""
    return repo.list_by_graph(graph_id)


@router.delete("/api/edges/{edge_id}", response_model=EdgeResponse)
def delete_edge(
    edge_id: UUID,
    repo: Any = Depends(get_edge_repo),
) -> Any:
    """Soft-delete an edge."""
    edge = repo.soft_delete(edge_id)
    if edge is None:
        raise EntityNotFoundError(f"Edge {edge_id} not found")
    return edge
