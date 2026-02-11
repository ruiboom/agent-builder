"""In-memory chat session store for manual agent testing."""

import uuid
from dataclasses import dataclass, field
from datetime import UTC, datetime
from typing import Any
from uuid import UUID

from scripts.storage.exceptions import EntityNotFoundError


@dataclass
class ChatSession:
    """A single chat session with an agent."""

    session_id: str
    agent_id: UUID
    agent: Any
    messages: list[dict[str, str]] = field(default_factory=list)
    created_at: datetime = field(default_factory=lambda: datetime.now(UTC))


class ChatStore:
    """In-memory store for chat sessions."""

    def __init__(self) -> None:
        self._sessions: dict[str, ChatSession] = {}

    def create_session(self, agent_id: UUID, agent: Any) -> ChatSession:
        """Create and register a new chat session."""
        session_id = str(uuid.uuid4())
        session = ChatSession(
            session_id=session_id,
            agent_id=agent_id,
            agent=agent,
        )
        self._sessions[session_id] = session
        return session

    def get_session(self, session_id: str) -> ChatSession | None:
        """Look up a session by ID. Returns None if not found."""
        return self._sessions.get(session_id)

    def delete_session(self, session_id: str) -> bool:
        """Remove a session. Returns True if it existed, False otherwise."""
        if session_id in self._sessions:
            del self._sessions[session_id]
            return True
        return False

    def send_message(self, session_id: str, message: str) -> str:
        """Send a message in a session, recording both user and assistant messages."""
        session = self._sessions.get(session_id)
        if session is None:
            raise EntityNotFoundError(f"Chat session not found: {session_id}")

        response: str = session.agent.send(message)
        session.messages.append({"role": "user", "content": message})
        session.messages.append({"role": "assistant", "content": response})
        return response

    def reset_session(self, session_id: str) -> None:
        """Reset the agent and clear the session's message history."""
        session = self._sessions.get(session_id)
        if session is None:
            raise EntityNotFoundError(f"Chat session not found: {session_id}")

        session.agent.reset()
        session.messages.clear()
