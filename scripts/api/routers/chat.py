"""Chat session endpoints — create, message, history, delete, reset."""

import logging
from typing import Any

from fastapi import APIRouter, Depends

from scripts.api.dependencies import (
    get_agent_repo,
    get_chat_store,
    get_graph_agent_factory,
)
from scripts.api.schemas.chat import (
    ChatHistoryResponse,
    ChatMessageRequest,
    ChatMessageResponse,
    ChatSessionCreate,
    ChatSessionResponse,
)
from scripts.storage.exceptions import EntityNotFoundError

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/chat", tags=["chat"])


@router.post("/sessions", status_code=201, response_model=ChatSessionResponse)
def create_chat_session(
    body: ChatSessionCreate,
    agent_repo: Any = Depends(get_agent_repo),
    graph_agent_factory: Any = Depends(get_graph_agent_factory),
    store: Any = Depends(get_chat_store),
) -> Any:
    """Create a new chat session."""
    agent = agent_repo.get_by_id(body.agent_id)
    if agent is None:
        raise EntityNotFoundError(f"Agent {body.agent_id} not found")

    graph_agent = graph_agent_factory(body.agent_id)

    session = store.create_session(agent_id=body.agent_id, agent=graph_agent)
    logger.info(
        "Created chat session %s for agent %s",
        session.session_id,
        body.agent_id,
    )
    return {
        "session_id": session.session_id,
        "agent_id": session.agent_id,
        "created_at": session.created_at,
    }


@router.post(
    "/sessions/{session_id}/messages",
    response_model=ChatMessageResponse,
)
def send_chat_message(
    session_id: str,
    body: ChatMessageRequest,
    store: Any = Depends(get_chat_store),
) -> Any:
    """Send a message in a chat session."""
    response = store.send_message(session_id, body.message)
    return {"response": response}


@router.get(
    "/sessions/{session_id}/history",
    response_model=ChatHistoryResponse,
)
def get_chat_history(
    session_id: str,
    store: Any = Depends(get_chat_store),
) -> Any:
    """Get chat session history."""
    session = store.get_session(session_id)
    if session is None:
        raise EntityNotFoundError(f"Chat session {session_id} not found")
    return {
        "session_id": session.session_id,
        "agent_id": session.agent_id,
        "messages": session.messages,
    }


@router.delete("/sessions/{session_id}")
def delete_chat_session(
    session_id: str,
    store: Any = Depends(get_chat_store),
) -> dict[str, str]:
    """Delete a chat session."""
    deleted = store.delete_session(session_id)
    if not deleted:
        raise EntityNotFoundError(f"Chat session {session_id} not found")
    logger.info("Deleted chat session %s", session_id)
    return {"status": "deleted"}


@router.post("/sessions/{session_id}/reset")
def reset_chat_session(
    session_id: str,
    store: Any = Depends(get_chat_store),
) -> dict[str, str]:
    """Reset a chat session."""
    store.reset_session(session_id)
    logger.info("Reset chat session %s", session_id)
    return {"status": "reset"}
