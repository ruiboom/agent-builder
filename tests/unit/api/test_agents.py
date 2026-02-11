"""Tests for Agent CRUD router."""

import uuid
from datetime import UTC, datetime
from types import SimpleNamespace
from typing import Any

from fastapi.testclient import TestClient
from scripts.api.main import create_app


def _make_agent(
    name: str = "test-agent",
    description: str | None = "A test agent",
    status: str = "draft",
    agent_id: uuid.UUID | None = None,
) -> SimpleNamespace:
    """Create a stub agent object."""
    return SimpleNamespace(
        id=agent_id or uuid.uuid4(),
        name=name,
        description=description,
        status=status,
        created_at=datetime.now(UTC),
        updated_at=datetime.now(UTC),
        deleted_at=None,
    )


class StubAgentRepo:
    """Stub agent repository for API tests."""

    def __init__(self, agents: list[Any] | None = None) -> None:
        self._agents = {a.id: a for a in (agents or [])}

    def create(self, **kwargs: Any) -> Any:
        from scripts.storage.exceptions import DuplicateEntityError

        for a in self._agents.values():
            if a.name == kwargs.get("name"):
                raise DuplicateEntityError(f"Agent {kwargs['name']} exists")
        agent = _make_agent(**kwargs)
        self._agents[agent.id] = agent
        return agent

    def get_by_id(self, id: uuid.UUID, include_deleted: bool = False) -> Any:
        return self._agents.get(id)

    def list(
        self,
        limit: int | None = None,
        offset: int | None = None,
        include_deleted: bool = False,
    ) -> list[Any]:
        agents = [a for a in self._agents.values() if a.deleted_at is None]
        if offset:
            agents = agents[offset:]
        if limit:
            agents = agents[:limit]
        return agents

    def update(self, id: uuid.UUID, **kwargs: Any) -> Any:
        agent = self._agents.get(id)
        if agent is None:
            return None
        for key, value in kwargs.items():
            setattr(agent, key, value)
        return agent

    def soft_delete(self, id: uuid.UUID) -> Any:
        agent = self._agents.get(id)
        if agent:
            agent.deleted_at = datetime.now(UTC)
        return agent


def _create_test_client(repo: StubAgentRepo | None = None) -> TestClient:
    """Create a TestClient with dependency overrides."""
    app = create_app()

    if repo is not None:
        from scripts.api.dependencies import get_agent_repo

        app.dependency_overrides[get_agent_repo] = lambda: repo

    return TestClient(app)


class TestAgentCreate:
    """Tests 5.1, 5.8: POST /api/agents."""

    def test_creates_agent_returns_201(self):
        """Test 5.1: Creates agent and returns 201."""
        repo = StubAgentRepo()
        client = _create_test_client(repo)

        response = client.post(
            "/api/agents",
            json={"name": "my-agent", "description": "A test agent"},
        )

        assert response.status_code == 201
        body = response.json()
        assert body["name"] == "my-agent"
        assert "id" in body
        assert "created_at" in body

    def test_rejects_duplicate_name(self):
        """Test 5.8: Duplicate name returns 409."""
        existing = _make_agent(name="my-agent")
        repo = StubAgentRepo(agents=[existing])
        client = _create_test_client(repo)

        response = client.post(
            "/api/agents",
            json={"name": "my-agent"},
        )

        assert response.status_code == 409


class TestAgentList:
    """Tests 5.2, 5.3: GET /api/agents."""

    def test_returns_paginated_list(self):
        """Test 5.2: Returns list with total count."""
        agents = [_make_agent(name=f"agent-{i}") for i in range(3)]
        repo = StubAgentRepo(agents=agents)
        client = _create_test_client(repo)

        response = client.get("/api/agents")

        assert response.status_code == 200
        body = response.json()
        assert body["total"] == 3
        assert len(body["items"]) == 3

    def test_respects_pagination_params(self):
        """Test 5.3: Limit and offset work."""
        agents = [_make_agent(name=f"agent-{i}") for i in range(5)]
        repo = StubAgentRepo(agents=agents)
        client = _create_test_client(repo)

        response = client.get("/api/agents?limit=2&offset=1")

        assert response.status_code == 200
        body = response.json()
        assert len(body["items"]) == 2


class TestAgentDetail:
    """Tests 5.4, 5.5: GET /api/agents/{id}."""

    def test_returns_agent_detail(self):
        """Test 5.4: Returns agent by ID."""
        agent = _make_agent(name="detail-agent")
        repo = StubAgentRepo(agents=[agent])
        client = _create_test_client(repo)

        response = client.get(f"/api/agents/{agent.id}")

        assert response.status_code == 200
        assert response.json()["name"] == "detail-agent"

    def test_returns_404_for_missing(self):
        """Test 5.5: 404 for non-existent agent."""
        repo = StubAgentRepo()
        client = _create_test_client(repo)

        response = client.get(f"/api/agents/{uuid.uuid4()}")

        assert response.status_code == 404


class TestAgentUpdate:
    """Test 5.6: PUT /api/agents/{id}."""

    def test_updates_agent(self):
        """Test 5.6: Updates agent fields."""
        agent = _make_agent(name="old-name")
        repo = StubAgentRepo(agents=[agent])
        client = _create_test_client(repo)

        response = client.put(
            f"/api/agents/{agent.id}",
            json={"name": "new-name"},
        )

        assert response.status_code == 200
        assert response.json()["name"] == "new-name"


class TestAgentDelete:
    """Test 5.7: DELETE /api/agents/{id}."""

    def test_soft_deletes_agent(self):
        """Test 5.7: Soft-deletes agent."""
        agent = _make_agent(name="delete-me")
        repo = StubAgentRepo(agents=[agent])
        client = _create_test_client(repo)

        response = client.delete(f"/api/agents/{agent.id}")

        assert response.status_code == 200
