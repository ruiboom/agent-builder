"""Tests for PythonFunction router."""

import uuid
from datetime import UTC, datetime
from types import SimpleNamespace
from typing import Any

from fastapi.testclient import TestClient
from scripts.api.main import create_app


def _make_fn(
    agent_id: uuid.UUID | None = None,
    name: str = "transform",
    code: str = "def run(state):\n    return state\n",
    description: str | None = None,
    version: int = 1,
    is_active: bool = True,
    fn_id: uuid.UUID | None = None,
) -> SimpleNamespace:
    return SimpleNamespace(
        id=fn_id or uuid.uuid4(),
        agent_id=agent_id or uuid.uuid4(),
        name=name,
        code=code,
        description=description,
        version=version,
        is_active=is_active,
        created_at=datetime.now(UTC),
        updated_at=datetime.now(UTC),
        deleted_at=None,
    )


class StubPythonFunctionRepo:
    def __init__(self, fns: list[Any] | None = None) -> None:
        self._fns = {f.id: f for f in (fns or [])}

    def get_by_id(self, id: uuid.UUID, include_deleted: bool = False) -> Any:
        return self._fns.get(id)

    def list_by_agent_id(self, agent_id: uuid.UUID) -> list[Any]:
        return [f for f in self._fns.values() if f.agent_id == agent_id]

    def create(self, **kwargs: Any) -> Any:
        fn = _make_fn(**kwargs)
        self._fns[fn.id] = fn
        return fn


class StubPythonFunctionService:
    def __init__(self) -> None:
        self._validate_errors: list[str] = []

    def create_version(
        self,
        agent_id: uuid.UUID,
        name: str,
        code: str,
        description: str | None = None,
    ) -> Any:
        return _make_fn(
            agent_id=agent_id,
            name=name,
            code=code,
            description=description,
        )

    def activate(self, function_id: uuid.UUID) -> Any:
        return _make_fn(fn_id=function_id, is_active=True)

    def rollback(self, agent_id: uuid.UUID, name: str, version: int) -> Any:
        return _make_fn(agent_id=agent_id, name=name, version=version, is_active=True)

    def validate_syntax(self, code: str) -> list[str]:
        return self._validate_errors


def _create_test_client(fn_repo=None, fn_service=None) -> TestClient:
    app = create_app()

    if fn_repo is not None:
        from scripts.api.dependencies import get_python_function_repo

        app.dependency_overrides[get_python_function_repo] = lambda: fn_repo

    if fn_service is not None:
        from scripts.api.dependencies import get_python_function_service

        app.dependency_overrides[get_python_function_service] = lambda: fn_service

    return TestClient(app)


class TestPythonFunctionCreate:
    """POST /api/python-functions."""

    def test_creates_function_version(self):
        """Creates function version and returns 201."""
        service = StubPythonFunctionService()
        client = _create_test_client(fn_service=service)

        response = client.post(
            "/api/python-functions",
            json={
                "agent_id": str(uuid.uuid4()),
                "name": "transform",
                "code": "def run(state):\n    return state\n",
            },
        )

        assert response.status_code == 201
        assert response.json()["version"] == 1


class TestPythonFunctionList:
    """GET /api/python-functions."""

    def test_lists_functions_by_agent(self):
        """Lists functions filtered by agent_id."""
        agent_id = uuid.uuid4()
        fns = [_make_fn(agent_id=agent_id), _make_fn(agent_id=agent_id, name="other")]
        repo = StubPythonFunctionRepo(fns=fns)
        client = _create_test_client(fn_repo=repo)

        response = client.get(f"/api/python-functions?agent_id={agent_id}")

        assert response.status_code == 200
        assert response.json()["total"] == 2


class TestPythonFunctionDetail:
    """GET /api/python-functions/{id}."""

    def test_returns_function_detail(self):
        """Returns function by ID."""
        fn = _make_fn()
        repo = StubPythonFunctionRepo(fns=[fn])
        client = _create_test_client(fn_repo=repo)

        response = client.get(f"/api/python-functions/{fn.id}")

        assert response.status_code == 200
        assert response.json()["name"] == "transform"


class TestPythonFunctionActivate:
    """POST /api/python-functions/{id}/activate."""

    def test_activates_version(self):
        """Activates function version."""
        service = StubPythonFunctionService()
        client = _create_test_client(fn_service=service)

        response = client.post(f"/api/python-functions/{uuid.uuid4()}/activate")

        assert response.status_code == 200
        assert response.json()["is_active"] is True


class TestPythonFunctionRollback:
    """POST /api/python-functions/rollback."""

    def test_rolls_back_to_version(self):
        """Rollback to specific version."""
        service = StubPythonFunctionService()
        client = _create_test_client(fn_service=service)

        response = client.post(
            "/api/python-functions/rollback",
            json={
                "agent_id": str(uuid.uuid4()),
                "name": "transform",
                "version": 1,
            },
        )

        assert response.status_code == 200
        assert response.json()["version"] == 1
        assert response.json()["is_active"] is True


class TestPythonFunctionValidate:
    """POST /api/python-functions/validate."""

    def test_validate_returns_valid(self):
        """Valid code returns is_valid=True."""
        service = StubPythonFunctionService()
        client = _create_test_client(fn_service=service)

        response = client.post(
            "/api/python-functions/validate",
            json={"code": "def run(state):\n    return state\n"},
        )

        assert response.status_code == 200
        assert response.json()["is_valid"] is True
        assert response.json()["errors"] == []

    def test_validate_returns_errors(self):
        """Invalid code returns is_valid=False with errors."""
        service = StubPythonFunctionService()
        service._validate_errors = ["Syntax error: invalid syntax (line 1)"]
        client = _create_test_client(fn_service=service)

        response = client.post(
            "/api/python-functions/validate",
            json={"code": "def run(state:\n"},
        )

        assert response.status_code == 200
        assert response.json()["is_valid"] is False
        assert len(response.json()["errors"]) == 1
