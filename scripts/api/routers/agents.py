"""Agent CRUD endpoints."""

from typing import Any
from uuid import UUID

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from scripts.api.dependencies import (
    get_agent_repo,
    get_graph_repo,
    get_session,
    get_template_service,
)
from scripts.api.schemas.agents import (
    AgentCreate,
    AgentListResponse,
    AgentResponse,
    AgentUpdate,
)
from scripts.api.schemas.graphs import GraphResponse
from scripts.core.graph.template_service import TemplateService
from scripts.models.graph import Graph
from scripts.storage.exceptions import EntityNotFoundError

router = APIRouter(prefix="/api/agents", tags=["agents"])


@router.post("", status_code=201, response_model=AgentResponse)
def create_agent(
    body: AgentCreate,
    template_id: str | None = None,
    repo: Any = Depends(get_agent_repo),
    graph_repo: Any = Depends(get_graph_repo),
    template_service: TemplateService = Depends(get_template_service),
) -> Any:
    """Create a new agent, optionally pre-populated from a template."""
    agent = repo.create(name=body.name, description=body.description, status="draft")
    if template_id is not None:
        graph = graph_repo.create(name=f"{agent.name} graph", agent_id=agent.id)
        template_service.apply_template(graph.id, template_id)
    return agent


@router.get("", response_model=AgentListResponse)
def list_agents(
    limit: int | None = None,
    offset: int | None = None,
    repo: Any = Depends(get_agent_repo),
) -> dict[str, Any]:
    """List all agents with pagination."""
    agents = repo.list(limit=limit, offset=offset)
    return {"items": agents, "total": len(agents)}


@router.get("/{agent_id}", response_model=AgentResponse)
def get_agent(
    agent_id: UUID,
    repo: Any = Depends(get_agent_repo),
) -> Any:
    """Get an agent by ID."""
    agent = repo.get_by_id(agent_id)
    if agent is None:
        raise EntityNotFoundError(f"Agent {agent_id} not found")
    return agent


@router.put("/{agent_id}", response_model=AgentResponse)
def update_agent(
    agent_id: UUID,
    body: AgentUpdate,
    repo: Any = Depends(get_agent_repo),
) -> Any:
    """Update an agent."""
    updates = body.model_dump(exclude_none=True)
    agent = repo.update(agent_id, **updates)
    if agent is None:
        raise EntityNotFoundError(f"Agent {agent_id} not found")
    return agent


@router.get("/{agent_id}/graph", response_model=GraphResponse)
def get_or_create_agent_graph(
    agent_id: UUID,
    session: Session = Depends(get_session),
    agent_repo: Any = Depends(get_agent_repo),
    graph_repo: Any = Depends(get_graph_repo),
) -> Any:
    """Get the graph for an agent, creating one if it doesn't exist."""
    agent = agent_repo.get_by_id(agent_id)
    if agent is None:
        raise EntityNotFoundError(f"Agent {agent_id} not found")
    stmt = (
        select(Graph)
        .where(Graph.agent_id == agent_id)
        .where(Graph.deleted_at.is_(None))
    )
    graph = session.execute(stmt).scalar_one_or_none()
    if graph is None:
        graph = graph_repo.create(name=f"{agent.name} graph", agent_id=agent_id)
    return graph


@router.delete("/{agent_id}", response_model=AgentResponse)
def delete_agent(
    agent_id: UUID,
    repo: Any = Depends(get_agent_repo),
) -> Any:
    """Soft-delete an agent."""
    agent = repo.soft_delete(agent_id)
    if agent is None:
        raise EntityNotFoundError(f"Agent {agent_id} not found")
    return agent
