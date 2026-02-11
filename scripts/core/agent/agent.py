"""Graph agent — ConversationAgent implementation wrapping a compiled graph."""

import logging
from typing import Any

from scripts.core.agent.types import AgentState

logger = logging.getLogger(__name__)


class GraphAgent:
    """Executes a compiled LangGraph graph as a ConversationAgent."""

    def __init__(self, compiled_graph: Any) -> None:
        if compiled_graph is None:
            raise ValueError("compiled_graph must not be None")
        self._graph = compiled_graph
        self._messages: list[dict[str, str]] = []

    def send(self, message: str) -> str:
        """Send a message and get a response from the agent."""
        self._messages.append({"role": "user", "content": message})

        state: AgentState = {
            "messages": list(self._messages),
            "current_response": "",
        }

        logger.debug("Invoking graph with %d messages", len(self._messages))
        result = self._graph.invoke(state)

        response: str = result["current_response"]
        self._messages.append({"role": "assistant", "content": response})

        return response

    def reset(self) -> None:
        """Clear conversation history."""
        logger.debug(
            "Resetting conversation (%d messages cleared)",
            len(self._messages),
        )
        self._messages = []
