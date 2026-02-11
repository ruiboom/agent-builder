"""Graph agent — ConversationAgent implementation wrapping a compiled graph."""

from typing import Any

from scripts.core.agent.types import AgentState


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

        result = self._graph.invoke(state)

        response: str = result["current_response"]
        self._messages.append({"role": "assistant", "content": response})

        return response

    def reset(self) -> None:
        """Clear conversation history."""
        self._messages = []
