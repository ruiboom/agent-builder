"""Tests for Agent execution router."""

import uuid
from datetime import UTC, datetime
from types import SimpleNamespace
from typing import Any

from fastapi.testclient import TestClient
from scripts.api.main import create_app


class StubGraphAgent:
    """Stub GraphAgent for execution tests."""

    def __init__(self, response: str = "Hi there", should_fail: bool = False) -> None:
        self._response = response
        self._should_fail = should_fail

    def send(self, message: str) -> str:
        if self._should_fail:
            raise RuntimeError("LLM provider error")
        return self._response

    def reset(self) -> None:
        pass


def _make_agent(
    name: str = "test-agent",
    agent_id: uuid.UUID | None = None,
    has_graph: bool = True,
) -> SimpleNamespace:
    agent = SimpleNamespace(
        id=agent_id or uuid.uuid4(),
        name=name,
        description=None,
        status="draft",
        created_at=datetime.now(UTC),
        updated_at=datetime.now(UTC),
        deleted_at=None,
    )
    if has_graph:
        agent.graph = SimpleNamespace(id=uuid.uuid4(), name="graph")
    else:
        agent.graph = None
    return agent


class StubAgentRepo:
    def __init__(self, agents: list[Any] | None = None) -> None:
        self._agents = {a.id: a for a in (agents or [])}

    def get_by_id(self, id: uuid.UUID, include_deleted: bool = False) -> Any:
        return self._agents.get(id)


def _create_test_client(agent_repo=None, graph_agent_factory=None) -> TestClient:
    app = create_app()

    if agent_repo is not None:
        from scripts.api.dependencies import get_agent_repo

        app.dependency_overrides[get_agent_repo] = lambda: agent_repo

    if graph_agent_factory is not None:
        from scripts.api.dependencies import get_graph_agent_factory

        app.dependency_overrides[get_graph_agent_factory] = lambda: graph_agent_factory

    return TestClient(app)


class TestExecuteEndpoint:
    """Tests 10.1-10.4: POST /api/agents/{id}/execute."""

    def test_returns_agent_response(self):
        """Test 10.1: Returns response from agent."""
        agent = _make_agent()
        repo = StubAgentRepo(agents=[agent])
        graph_agent = StubGraphAgent(response="Hi there")

        def factory(agent_id):
            return graph_agent

        client = _create_test_client(agent_repo=repo, graph_agent_factory=factory)

        response = client.post(
            f"/api/agents/{agent.id}/execute",
            json={"message": "Hello"},
        )

        assert response.status_code == 200
        assert response.json()["response"] == "Hi there"

    def test_returns_404_for_missing_agent(self):
        """Test 10.2: 404 for non-existent agent."""
        repo = StubAgentRepo()
        client = _create_test_client(agent_repo=repo)

        response = client.post(
            f"/api/agents/{uuid.uuid4()}/execute",
            json={"message": "Hello"},
        )

        assert response.status_code == 404

    def test_returns_422_when_no_graph(self):
        """Test 10.3: 422 when agent has no graph."""
        agent = _make_agent(has_graph=False)
        repo = StubAgentRepo(agents=[agent])

        def factory(agent_id):
            raise ValueError("Agent has no compiled graph")

        client = _create_test_client(agent_repo=repo, graph_agent_factory=factory)

        response = client.post(
            f"/api/agents/{agent.id}/execute",
            json={"message": "Hello"},
        )

        assert response.status_code == 422

    def test_returns_502_on_llm_error(self):
        """Test 10.4: 502 on LLM provider error."""
        agent = _make_agent()
        repo = StubAgentRepo(agents=[agent])
        graph_agent = StubGraphAgent(should_fail=True)

        def factory(agent_id):
            return graph_agent

        client = _create_test_client(agent_repo=repo, graph_agent_factory=factory)

        response = client.post(
            f"/api/agents/{agent.id}/execute",
            json={"message": "Hello"},
        )

        assert response.status_code == 502
