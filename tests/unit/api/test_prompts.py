"""Tests for Prompt router."""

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
        self._prompts = {p.id: p for p in (prompts or [])}

    def get_by_id(self, id: uuid.UUID, include_deleted: bool = False) -> Any:
        return self._prompts.get(id)

    def create(self, **kwargs: Any) -> Any:
        prompt = _make_prompt(**kwargs)
        self._prompts[prompt.id] = prompt
        return prompt


class StubPromptService:
    def __init__(
        self, rendered: str = "You are assistant", should_fail: bool = False
    ) -> None:
        self._rendered = rendered
        self._should_fail = should_fail

    def create_version(
        self,
        agent_id: uuid.UUID,
        name: str,
        content: str,
        variables: list[str],
    ) -> Any:
        return _make_prompt(
            agent_id=agent_id,
            name=name,
            content=content,
            variables=variables,
        )

    def activate(self, prompt_id: uuid.UUID) -> Any:
        return _make_prompt(prompt_id=prompt_id, is_active=True)

    def rollback(self, agent_id: uuid.UUID, name: str, version: int) -> Any:
        return _make_prompt(
            agent_id=agent_id, name=name, version=version, is_active=True
        )

    def render(self, prompt_id: uuid.UUID, variables: dict[str, Any]) -> str:
        if self._should_fail:
            from jinja2 import UndefinedError

            raise UndefinedError("'role' is undefined")
        return self._rendered


def _create_test_client(prompt_repo=None, prompt_service=None) -> TestClient:
    app = create_app()

    if prompt_repo is not None:
        from scripts.api.dependencies import get_prompt_repo

        app.dependency_overrides[get_prompt_repo] = lambda: prompt_repo

    if prompt_service is not None:
        from scripts.api.dependencies import get_prompt_service

        app.dependency_overrides[get_prompt_service] = lambda: prompt_service

    return TestClient(app)


class TestPromptCreate:
    """Test 9.1: POST /api/prompts."""

    def test_creates_prompt_version(self):
        """Test 9.1: Creates prompt version and returns 201."""
        service = StubPromptService()
        client = _create_test_client(prompt_service=service)

        response = client.post(
            "/api/prompts",
            json={
                "agent_id": str(uuid.uuid4()),
                "name": "system",
                "content": "You are {{role}}",
                "variables": ["role"],
            },
        )

        assert response.status_code == 201
        assert response.json()["version"] == 1


class TestPromptDetail:
    """Test 9.2: GET /api/prompts/{id}."""

    def test_returns_prompt_detail(self):
        """Test 9.2: Returns prompt by ID."""
        prompt = _make_prompt()
        repo = StubPromptRepo(prompts=[prompt])
        client = _create_test_client(prompt_repo=repo)

        response = client.get(f"/api/prompts/{prompt.id}")

        assert response.status_code == 200
        assert response.json()["name"] == "system"


class TestPromptActivate:
    """Test 9.3: POST /api/prompts/{id}/activate."""

    def test_activates_version(self):
        """Test 9.3: Activates prompt version."""
        service = StubPromptService()
        client = _create_test_client(prompt_service=service)

        response = client.post(f"/api/prompts/{uuid.uuid4()}/activate")

        assert response.status_code == 200
        assert response.json()["is_active"] is True


class TestPromptRollback:
    """Test 9.4: POST /api/prompts/rollback."""

    def test_rolls_back_to_version(self):
        """Test 9.4: Rollback to specific version."""
        service = StubPromptService()
        client = _create_test_client(prompt_service=service)

        response = client.post(
            "/api/prompts/rollback",
            json={
                "agent_id": str(uuid.uuid4()),
                "name": "system",
                "version": 1,
            },
        )

        assert response.status_code == 200
        assert response.json()["version"] == 1
        assert response.json()["is_active"] is True


class TestPromptRender:
    """Tests 9.5-9.6: POST /api/prompts/{id}/render."""

    def test_renders_template(self):
        """Test 9.5: Renders template with variables."""
        service = StubPromptService(rendered="You are assistant")
        client = _create_test_client(prompt_service=service)

        response = client.post(
            f"/api/prompts/{uuid.uuid4()}/render",
            json={"variables": {"role": "assistant"}},
        )

        assert response.status_code == 200
        assert response.json()["rendered"] == "You are assistant"

    def test_render_returns_422_for_undefined_variable(self):
        """Test 9.6: Undefined variable returns 422."""
        service = StubPromptService(should_fail=True)
        client = _create_test_client(prompt_service=service)

        response = client.post(
            f"/api/prompts/{uuid.uuid4()}/render",
            json={"variables": {}},
        )

        assert response.status_code == 422
