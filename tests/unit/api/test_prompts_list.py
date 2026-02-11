"""Tests for Prompt list endpoint (T3.1–T3.4)."""

import uuid
from datetime import UTC, datetime
from types import SimpleNamespace
from typing import Any

from fastapi.testclient import TestClient
from scripts.api.main import create_app


def _make_prompt(
    agent_id: uuid.UUID | None = None,
    name: str = "system",
    content: str = "You are {{role}}",
    variables: list[str] | None = None,
    version: int = 1,
    is_active: bool = True,
    prompt_id: uuid.UUID | None = None,
) -> SimpleNamespace:
    return SimpleNamespace(
        id=prompt_id or uuid.uuid4(),
        agent_id=agent_id or uuid.uuid4(),
        name=name,
        content=content,
        variables=variables or ["role"],
        version=version,
        is_active=is_active,
        created_at=datetime.now(UTC),
        updated_at=datetime.now(UTC),
        deleted_at=None,
    )


class StubPromptRepo:
    def __init__(self, prompts: list[Any] | None = None) -> None:
        self._prompts = prompts or []

    def list_by_agent_id(self, agent_id: uuid.UUID) -> list[Any]:
        return [p for p in self._prompts if p.agent_id == agent_id]

    def get_by_id(self, id: uuid.UUID, include_deleted: bool = False) -> Any:
        for p in self._prompts:
            if p.id == id:
                return p
        return None


def _create_test_client(prompt_repo=None) -> TestClient:
    app = create_app()

    if prompt_repo is not None:
        from scripts.api.dependencies import get_prompt_repo

        app.dependency_overrides[get_prompt_repo] = lambda: prompt_repo

    return TestClient(app)


class TestPromptListFiltered:
    """T3.1: GET /api/prompts returns prompts filtered by agent_id."""

    def test_returns_prompts_for_agent(self):
        agent_a = uuid.uuid4()
        agent_b = uuid.uuid4()
        prompts = [
            _make_prompt(agent_id=agent_a, name="p1"),
            _make_prompt(agent_id=agent_a, name="p2"),
            _make_prompt(agent_id=agent_a, name="p3"),
            _make_prompt(agent_id=agent_b, name="p4"),
            _make_prompt(agent_id=agent_b, name="p5"),
        ]
        repo = StubPromptRepo(prompts=prompts)
        client = _create_test_client(prompt_repo=repo)

        response = client.get(f"/api/prompts?agent_id={agent_a}")

        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 3
        assert len(data["items"]) == 3
        for item in data["items"]:
            assert item["agent_id"] == str(agent_a)


class TestPromptListEmpty:
    """T3.2: GET /api/prompts returns empty list when no prompts exist for agent."""

    def test_returns_empty_list(self):
        repo = StubPromptRepo(prompts=[])
        client = _create_test_client(prompt_repo=repo)

        response = client.get(f"/api/prompts?agent_id={uuid.uuid4()}")

        assert response.status_code == 200
        data = response.json()
        assert data["items"] == []
        assert data["total"] == 0


class TestPromptListMissingParam:
    """T3.3: GET /api/prompts returns 422 when agent_id missing."""

    def test_returns_422_without_agent_id(self):
        repo = StubPromptRepo(prompts=[])
        client = _create_test_client(prompt_repo=repo)

        response = client.get("/api/prompts")

        assert response.status_code == 422


class TestPromptListAllVersions:
    """T3.4: GET /api/prompts returns all versions grouped correctly."""

    def test_returns_all_versions(self):
        agent_id = uuid.uuid4()
        prompts = [
            _make_prompt(agent_id=agent_id, name="system", version=1, is_active=False),
            _make_prompt(agent_id=agent_id, name="system", version=2, is_active=False),
            _make_prompt(agent_id=agent_id, name="system", version=3, is_active=True),
        ]
        repo = StubPromptRepo(prompts=prompts)
        client = _create_test_client(prompt_repo=repo)

        response = client.get(f"/api/prompts?agent_id={agent_id}")

        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 3
        assert len(data["items"]) == 3
        active_count = sum(1 for item in data["items"] if item["is_active"])
        inactive_count = sum(1 for item in data["items"] if not item["is_active"])
        assert active_count == 1
        assert inactive_count == 2
