"""Agent CRUD endpoints."""

from typing import Any
from uuid import UUID

from fastapi import APIRouter, Depends

from scripts.api.dependencies import get_agent_repo
from scripts.api.schemas.agents import (
    AgentCreate,
    AgentListResponse,
    AgentResponse,
    AgentUpdate,
)
from scripts.storage.exceptions import EntityNotFoundError

router = APIRouter(prefix="/api/agents", tags=["agents"])


@router.post("", status_code=201, response_model=AgentResponse)
def create_agent(
    body: AgentCreate,
    repo: Any = Depends(get_agent_repo),
) -> Any:
    """Create a new agent."""
    return repo.create(name=body.name, description=body.description, status="draft")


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
