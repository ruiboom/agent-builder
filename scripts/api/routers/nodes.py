"""Node CRUD endpoints."""

from typing import Any
from uuid import UUID

from fastapi import APIRouter, Depends

from scripts.api.dependencies import get_node_repo
from scripts.api.schemas.nodes import NodeCreate, NodeResponse, NodeUpdate
from scripts.storage.exceptions import EntityNotFoundError

router = APIRouter(tags=["nodes"])


@router.post(
    "/api/graphs/{graph_id}/nodes",
    status_code=201,
    response_model=NodeResponse,
)
def create_node(
    graph_id: UUID,
    body: NodeCreate,
    repo: Any = Depends(get_node_repo),
) -> Any:
    """Create a new node in a graph."""
    kwargs: dict[str, Any] = {
        "graph_id": graph_id,
        "name": body.name,
        "node_type": body.node_type,
    }
    if body.position_x is not None:
        kwargs["position_x"] = body.position_x
    if body.position_y is not None:
        kwargs["position_y"] = body.position_y
    if body.configuration:
        kwargs["configuration"] = body.configuration
    return repo.create(**kwargs)


@router.get(
    "/api/graphs/{graph_id}/nodes",
    response_model=list[NodeResponse],
)
def list_nodes(
    graph_id: UUID,
    repo: Any = Depends(get_node_repo),
) -> Any:
    """List all nodes for a graph."""
    return repo.list_by_graph(graph_id)


@router.put("/api/nodes/{node_id}", response_model=NodeResponse)
def update_node(
    node_id: UUID,
    body: NodeUpdate,
    repo: Any = Depends(get_node_repo),
) -> Any:
    """Update a node."""
    updates = body.model_dump(exclude_none=True)
    node = repo.update(node_id, **updates)
    if node is None:
        raise EntityNotFoundError(f"Node {node_id} not found")
    return node


@router.delete("/api/nodes/{node_id}", response_model=NodeResponse)
def delete_node(
    node_id: UUID,
    repo: Any = Depends(get_node_repo),
) -> Any:
    """Soft-delete a node."""
    node = repo.soft_delete(node_id)
    if node is None:
        raise EntityNotFoundError(f"Node {node_id} not found")
    return node
