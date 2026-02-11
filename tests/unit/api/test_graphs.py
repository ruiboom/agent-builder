"""Tests for Graph CRUD + actions router."""

import uuid
from datetime import UTC, datetime
from types import SimpleNamespace
from typing import Any

from fastapi.testclient import TestClient
from scripts.api.main import create_app
from scripts.core.graph.types import (
    GraphNotValidatedError,
    ValidationError,
    ValidationResult,
)


def _make_graph(
    name: str = "test-graph",
    agent_id: uuid.UUID | None = None,
    graph_id: uuid.UUID | None = None,
) -> SimpleNamespace:
    return SimpleNamespace(
        id=graph_id or uuid.uuid4(),
        name=name,
        description=None,
        agent_id=agent_id or uuid.uuid4(),
        created_at=datetime.now(UTC),
        updated_at=datetime.now(UTC),
        deleted_at=None,
    )


class StubGraphRepo:
    def __init__(self, graphs: list[Any] | None = None) -> None:
        self._graphs = {g.id: g for g in (graphs or [])}

    def create(self, **kwargs: Any) -> Any:
        graph = _make_graph(**kwargs)
        self._graphs[graph.id] = graph
        return graph

    def get_by_id(self, id: uuid.UUID, include_deleted: bool = False) -> Any:
        return self._graphs.get(id)

    def list(self, limit=None, offset=None, include_deleted=False) -> list:
        return list(self._graphs.values())

    def update(self, id: uuid.UUID, **kwargs: Any) -> Any:
        graph = self._graphs.get(id)
        if graph:
            for k, v in kwargs.items():
                setattr(graph, k, v)
        return graph

    def soft_delete(self, id: uuid.UUID) -> Any:
        graph = self._graphs.get(id)
        if graph:
            graph.deleted_at = datetime.now(UTC)
        return graph


class StubGraphValidator:
    def __init__(self, result: ValidationResult | None = None) -> None:
        self._result = result or ValidationResult(is_valid=True, errors=[])

    def validate(self, graph_id: uuid.UUID) -> ValidationResult:
        return self._result


class StubGraphCompiler:
    def __init__(self, should_fail: bool = False) -> None:
        self._should_fail = should_fail

    def compile(self, graph_id: uuid.UUID, node_executor: Any = None) -> Any:
        if self._should_fail:
            raise GraphNotValidatedError("Graph failed validation")
        return SimpleNamespace(name="compiled")


def _create_test_client(graph_repo=None, validator=None, compiler=None) -> TestClient:
    app = create_app()

    if graph_repo is not None:
        from scripts.api.dependencies import get_graph_repo

        app.dependency_overrides[get_graph_repo] = lambda: graph_repo

    if validator is not None:
        from scripts.api.dependencies import get_graph_validator

        app.dependency_overrides[get_graph_validator] = lambda: validator

    if compiler is not None:
        from scripts.api.dependencies import get_graph_compiler

        app.dependency_overrides[get_graph_compiler] = lambda: compiler

    return TestClient(app)


class TestGraphCRUD:
    """Tests 6.1-6.2: Graph CRUD endpoints."""

    def test_creates_graph_returns_201(self):
        """Test 6.1: POST /api/graphs creates graph."""
        repo = StubGraphRepo()
        client = _create_test_client(graph_repo=repo)

        response = client.post(
            "/api/graphs",
            json={"name": "main-graph", "agent_id": str(uuid.uuid4())},
        )

        assert response.status_code == 201
        assert response.json()["name"] == "main-graph"

    def test_get_graph_returns_detail(self):
        """Test 6.2: GET /api/graphs/{id} returns graph."""
        graph = _make_graph(name="my-graph")
        repo = StubGraphRepo(graphs=[graph])
        client = _create_test_client(graph_repo=repo)

        response = client.get(f"/api/graphs/{graph.id}")

        assert response.status_code == 200
        assert response.json()["name"] == "my-graph"


class TestGraphValidation:
    """Tests 6.3-6.4: Graph validation endpoint."""

    def test_validate_returns_valid_result(self):
        """Test 6.3: POST /api/graphs/{id}/validate returns valid."""
        graph = _make_graph()
        repo = StubGraphRepo(graphs=[graph])
        validator = StubGraphValidator(
            result=ValidationResult(is_valid=True, errors=[])
        )
        client = _create_test_client(graph_repo=repo, validator=validator)

        response = client.post(f"/api/graphs/{graph.id}/validate")

        assert response.status_code == 200
        body = response.json()
        assert body["is_valid"] is True
        assert body["errors"] == []

    def test_validate_returns_errors(self):
        """Test 6.4: Validation errors returned in response."""
        graph = _make_graph()
        repo = StubGraphRepo(graphs=[graph])
        validator = StubGraphValidator(
            result=ValidationResult(
                is_valid=False,
                errors=[
                    ValidationError(
                        error_type="missing_entry",
                        message="No entry node",
                    )
                ],
            )
        )
        client = _create_test_client(graph_repo=repo, validator=validator)

        response = client.post(f"/api/graphs/{graph.id}/validate")

        assert response.status_code == 200
        body = response.json()
        assert body["is_valid"] is False
        assert len(body["errors"]) == 1
        assert body["errors"][0]["error_type"] == "missing_entry"


class TestGraphCompilation:
    """Tests 6.5-6.6: Graph compilation endpoint."""

    def test_compile_returns_success(self):
        """Test 6.5: POST /api/graphs/{id}/compile succeeds."""
        graph = _make_graph()
        repo = StubGraphRepo(graphs=[graph])
        compiler = StubGraphCompiler(should_fail=False)
        client = _create_test_client(graph_repo=repo, compiler=compiler)

        response = client.post(f"/api/graphs/{graph.id}/compile")

        assert response.status_code == 200
        assert response.json()["status"] == "compiled"

    def test_compile_returns_422_on_invalid_graph(self):
        """Test 6.6: Compile returns 422 when graph invalid."""
        graph = _make_graph()
        repo = StubGraphRepo(graphs=[graph])
        compiler = StubGraphCompiler(should_fail=True)
        client = _create_test_client(graph_repo=repo, compiler=compiler)

        response = client.post(f"/api/graphs/{graph.id}/compile")

        assert response.status_code == 422
