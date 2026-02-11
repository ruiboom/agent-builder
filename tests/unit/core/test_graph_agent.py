"""Tests for GraphAgent — ConversationAgent implementation wrapping compiled graphs."""

from typing import Any

import pytest
from scripts.core.agent.agent import GraphAgent
from scripts.core.testing.types import ConversationAgent


class StubCompiledGraph:
    """Stub compiled graph that returns canned responses."""

    def __init__(self, responses: list[str] | None = None) -> None:
        self._responses = responses or ["hello"]
        self._call_count = 0
        self.last_input: Any = None

    def invoke(self, state: dict[str, Any]) -> dict[str, Any]:
        self.last_input = state
        response = self._responses[min(self._call_count, len(self._responses) - 1)]
        self._call_count += 1

        messages = list(state.get("messages", []))
        messages.append({"role": "assistant", "content": response})

        return {
            "messages": messages,
            "current_response": response,
        }


class TestGraphAgentProtocol:
    """Test 3.1: GraphAgent implements ConversationAgent protocol."""

    def test_satisfies_conversation_agent_protocol(self):
        graph = StubCompiledGraph()
        agent = GraphAgent(compiled_graph=graph)
        assert isinstance(agent, ConversationAgent)


class TestGraphAgentSend:
    """Tests 3.2-3.6: GraphAgent.send behaviour."""

    def test_send_appends_user_message_and_returns_response(self):
        """Test 3.2: send() returns response from graph execution."""
        graph = StubCompiledGraph(responses=["hello"])
        agent = GraphAgent(compiled_graph=graph)

        result = agent.send("hi")

        assert result == "hello"

    def test_send_maintains_conversation_history(self):
        """Test 3.3: History accumulates across send() calls."""
        graph = StubCompiledGraph(responses=["hello", "fine thanks"])
        agent = GraphAgent(compiled_graph=graph)

        agent.send("hi")
        agent.send("how are you")

        # Second call should include history from first call
        last_input = graph.last_input
        messages = last_input["messages"]
        assert len(messages) >= 3  # hi, hello, how are you

    def test_reset_clears_history(self):
        """Test 3.4: reset() clears conversation history."""
        graph = StubCompiledGraph(responses=["hello", "hey"])
        agent = GraphAgent(compiled_graph=graph)

        agent.send("hi")
        agent.reset()
        agent.send("hello")

        # After reset, second send should have clean history
        last_input = graph.last_input
        messages = last_input["messages"]
        # Should only have the new message, not the old "hi"
        user_messages = [m for m in messages if m["role"] == "user"]
        assert len(user_messages) == 1
        assert user_messages[0]["content"] == "hello"

    def test_send_invokes_compiled_graph(self):
        """Test 3.5: Graph.invoke called with state containing messages."""
        graph = StubCompiledGraph()
        agent = GraphAgent(compiled_graph=graph)

        agent.send("test message")

        assert graph.last_input is not None
        assert "messages" in graph.last_input
        assert any(m["content"] == "test message" for m in graph.last_input["messages"])

    def test_send_works_with_multi_node_graph(self):
        """Test 3.6: Works with multi-node graph returning final output."""
        # Stub simulates a multi-node graph that produces a final response
        graph = StubCompiledGraph(responses=["final output"])
        agent = GraphAgent(compiled_graph=graph)

        result = agent.send("process this")

        assert result == "final output"


class TestGraphAgentErrors:
    """Test 3.7: GraphAgent error handling."""

    def test_raises_when_no_graph(self):
        """Test 3.7: Raises ValueError when compiled_graph is None."""
        with pytest.raises((ValueError, TypeError)):
            GraphAgent(compiled_graph=None)
