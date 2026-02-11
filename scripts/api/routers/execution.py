"""Agent execution endpoint."""

import logging
from typing import Any
from uuid import UUID

from fastapi import APIRouter, Depends

from scripts.api.dependencies import get_agent_repo, get_graph_agent_factory
from scripts.api.schemas.execution import ExecuteRequest, ExecuteResponse
from scripts.storage.exceptions import EntityNotFoundError

logger = logging.getLogger(__name__)

router = APIRouter(tags=["execution"])


@router.post(
    "/api/agents/{agent_id}/execute",
    response_model=ExecuteResponse,
)
def execute_agent(
    agent_id: UUID,
    body: ExecuteRequest,
    agent_repo: Any = Depends(get_agent_repo),
    graph_agent_factory: Any = Depends(get_graph_agent_factory),
) -> Any:
    """Execute an agent with a message."""
    agent = agent_repo.get_by_id(agent_id)
    if agent is None:
        raise EntityNotFoundError(f"Agent {agent_id} not found")

    graph_agent = graph_agent_factory(agent_id)

    logger.info("Executing agent %s", agent_id)
    response = graph_agent.send(body.message)
    logger.info("Agent %s responded (%d chars)", agent_id, len(response))

    return {"response": response}
