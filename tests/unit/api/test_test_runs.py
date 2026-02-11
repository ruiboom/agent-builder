"""Tests for TestRun router."""

from __future__ import annotations

import uuid
from datetime import UTC, datetime
from types import SimpleNamespace
from typing import Any

from fastapi.testclient import TestClient
from scripts.api.main import create_app
from scripts.core.testing.types import ComparisonResult


def _make_agent(
    agent_id: uuid.UUID | None = None,
) -> SimpleNamespace:
    return SimpleNamespace(
        id=agent_id or uuid.uuid4(),
        name="test-agent",
        description=None,
        status="draft",
        created_at=datetime.now(UTC),
        updated_at=datetime.now(UTC),
        deleted_at=None,
    )


def _make_test_run(
    run_id: uuid.UUID | None = None,
    test_set_id: uuid.UUID | None = None,
    agent_id: uuid.UUID | None = None,
    status: str = "completed",
) -> SimpleNamespace:
    return SimpleNamespace(
        id=run_id or uuid.uuid4(),
        test_set_id=test_set_id or uuid.uuid4(),
        agent_id=agent_id or uuid.uuid4(),
        status=status,
        started_at=datetime.now(UTC),
        completed_at=datetime.now(UTC),
        created_at=datetime.now(UTC),
        updated_at=datetime.now(UTC),
        deleted_at=None,
    )


class StubAgentRepo:
    def __init__(self, agents: list[Any] | None = None) -> None:
        self._agents = {a.id: a for a in (agents or [])}

    def get_by_id(self, id: uuid.UUID, include_deleted: bool = False) -> Any:
        return self._agents.get(id)


class StubGraphAgent:
    def __init__(self, response: str = "Hi there") -> None:
        self._response = response

    def send(self, message: str) -> str:
        return self._response

    def reset(self) -> None:
        pass


class StubTestRunner:
    """Stub TestRunner for API tests."""

    def __init__(self, result: Any | None = None) -> None:
        self._result = result
        self.last_call: dict[str, Any] | None = None

    def run(
        self,
        test_set_id: uuid.UUID,
        agent_id: uuid.UUID,
        agent: Any,
        evaluators: Any,
    ) -> Any:
        self.last_call = {
            "test_set_id": test_set_id,
            "agent_id": agent_id,
        }
        return self._result


class StubTestRunRepo:
    def __init__(self, runs: list[Any] | None = None) -> None:
        self._runs = {r.id: r for r in (runs or [])}

    def get_by_id(self, id: uuid.UUID, include_deleted: bool = False) -> Any:
        return self._runs.get(id)

    def list(
        self,
        limit: int | None = None,
        offset: int | None = None,
        include_deleted: bool = False,
    ) -> Any:
        return [*self._runs.values()]

    def list_by_test_set_id(self, test_set_id: uuid.UUID) -> Any:
        return [r for r in self._runs.values() if r.test_set_id == test_set_id]

    def list_by_agent_id(self, agent_id: uuid.UUID) -> Any:
        return [r for r in self._runs.values() if r.agent_id == agent_id]


class StubRunComparator:
    """Stub RunComparator for API tests."""

    def __init__(self, result: ComparisonResult | None = None) -> None:
        self._result = result

    def compare(
        self,
        baseline_run_id: uuid.UUID,
        current_run_id: uuid.UUID,
        thresholds: dict[str, float] | None = None,
    ) -> ComparisonResult:
        if self._result is None:
            from scripts.storage.exceptions import EntityNotFoundError

            raise EntityNotFoundError("Run not found")
        return self._result


def _create_test_client(
    test_run_repo: StubTestRunRepo | None = None,
    test_runner: StubTestRunner | None = None,
    comparator: StubRunComparator | None = None,
    agent_repo: StubAgentRepo | None = None,
    graph_agent_factory: Any = None,
    evaluator_registry: dict[str, Any] | None = None,
) -> TestClient:
    app = create_app()

    from scripts.api.dependencies import (
        get_agent_repo,
        get_evaluator_registry,
        get_graph_agent_factory,
        get_run_comparator,
        get_test_run_repo,
        get_test_runner,
    )

    if test_run_repo is not None:
        app.dependency_overrides[get_test_run_repo] = lambda: test_run_repo
    if test_runner is not None:
        app.dependency_overrides[get_test_runner] = lambda: test_runner
    if comparator is not None:
        app.dependency_overrides[get_run_comparator] = lambda: comparator
    if agent_repo is not None:
        app.dependency_overrides[get_agent_repo] = lambda: agent_repo
    if graph_agent_factory is not None:
        app.dependency_overrides[get_graph_agent_factory] = lambda: graph_agent_factory
    if evaluator_registry is not None:
        app.dependency_overrides[get_evaluator_registry] = lambda: evaluator_registry

    return TestClient(app)


class TestTestRunCreate:
    """POST /api/test-runs."""

    def test_starts_run_returns_201(self):
        agent = _make_agent()
        run = _make_test_run(agent_id=agent.id)
        agent_repo = StubAgentRepo(agents=[agent])
        runner = StubTestRunner(result=run)
        graph_agent = StubGraphAgent()
        registry = {"exact_match": SimpleNamespace(name="exact_match")}

        client = _create_test_client(
            test_runner=runner,
            agent_repo=agent_repo,
            graph_agent_factory=lambda aid: graph_agent,
            evaluator_registry=registry,
        )

        response = client.post(
            "/api/test-runs",
            json={
                "test_set_id": str(run.test_set_id),
                "agent_id": str(agent.id),
                "evaluator_names": ["exact_match"],
            },
        )

        assert response.status_code == 201

    def test_returns_404_if_agent_not_found(self):
        agent_repo = StubAgentRepo()
        runner = StubTestRunner()
        registry = {"exact_match": SimpleNamespace(name="exact_match")}

        client = _create_test_client(
            test_runner=runner,
            agent_repo=agent_repo,
            graph_agent_factory=lambda aid: StubGraphAgent(),
            evaluator_registry=registry,
        )

        response = client.post(
            "/api/test-runs",
            json={
                "test_set_id": str(uuid.uuid4()),
                "agent_id": str(uuid.uuid4()),
                "evaluator_names": ["exact_match"],
            },
        )

        assert response.status_code == 404

    def test_returns_422_if_evaluator_name_invalid(self):
        agent = _make_agent()
        agent_repo = StubAgentRepo(agents=[agent])
        runner = StubTestRunner()
        registry = {"exact_match": SimpleNamespace(name="exact_match")}

        client = _create_test_client(
            test_runner=runner,
            agent_repo=agent_repo,
            graph_agent_factory=lambda aid: StubGraphAgent(),
            evaluator_registry=registry,
        )

        response = client.post(
            "/api/test-runs",
            json={
                "test_set_id": str(uuid.uuid4()),
                "agent_id": str(agent.id),
                "evaluator_names": ["nonexistent"],
            },
        )

        assert response.status_code == 422

    def test_returns_422_if_factory_raises(self):
        agent = _make_agent()
        agent_repo = StubAgentRepo(agents=[agent])
        runner = StubTestRunner()
        registry = {"exact_match": SimpleNamespace(name="exact_match")}

        def failing_factory(aid: Any) -> None:
            raise ValueError("No compiled graph")

        client = _create_test_client(
            test_runner=runner,
            agent_repo=agent_repo,
            graph_agent_factory=failing_factory,
            evaluator_registry=registry,
        )

        response = client.post(
            "/api/test-runs",
            json={
                "test_set_id": str(uuid.uuid4()),
                "agent_id": str(agent.id),
                "evaluator_names": ["exact_match"],
            },
        )

        assert response.status_code == 422


class TestTestRunList:
    """GET /api/test-runs."""

    def test_returns_all_runs(self):
        runs = [_make_test_run() for _ in range(3)]
        repo = StubTestRunRepo(runs=runs)
        client = _create_test_client(test_run_repo=repo)

        response = client.get("/api/test-runs")

        assert response.status_code == 200
        assert response.json()["total"] == 3

    def test_filters_by_test_set_id(self):
        ts_id = uuid.uuid4()
        runs = [
            _make_test_run(test_set_id=ts_id),
            _make_test_run(test_set_id=ts_id),
            _make_test_run(),
        ]
        repo = StubTestRunRepo(runs=runs)
        client = _create_test_client(test_run_repo=repo)

        response = client.get(f"/api/test-runs?test_set_id={ts_id}")

        assert response.status_code == 200
        assert response.json()["total"] == 2

    def test_filters_by_agent_id(self):
        a_id = uuid.uuid4()
        runs = [
            _make_test_run(agent_id=a_id),
            _make_test_run(),
        ]
        repo = StubTestRunRepo(runs=runs)
        client = _create_test_client(test_run_repo=repo)

        response = client.get(f"/api/test-runs?agent_id={a_id}")

        assert response.status_code == 200
        assert response.json()["total"] == 1


class TestTestRunDetail:
    """GET /api/test-runs/{id}."""

    def test_returns_run_detail(self):
        run = _make_test_run()
        repo = StubTestRunRepo(runs=[run])
        client = _create_test_client(test_run_repo=repo)

        response = client.get(f"/api/test-runs/{run.id}")

        assert response.status_code == 200
        assert response.json()["status"] == "completed"

    def test_returns_404_for_missing(self):
        repo = StubTestRunRepo()
        client = _create_test_client(test_run_repo=repo)

        response = client.get(f"/api/test-runs/{uuid.uuid4()}")

        assert response.status_code == 404


class TestTestRunCompare:
    """POST /api/test-runs/compare."""

    def test_compares_two_runs(self):
        result = ComparisonResult(
            baseline_run_id=uuid.uuid4(),
            current_run_id=uuid.uuid4(),
            cases=[],
            total_regressions=0,
        )
        comparator = StubRunComparator(result=result)
        client = _create_test_client(comparator=comparator)

        response = client.post(
            "/api/test-runs/compare",
            json={
                "baseline_run_id": str(result.baseline_run_id),
                "current_run_id": str(result.current_run_id),
            },
        )

        assert response.status_code == 200
        body = response.json()
        assert body["total_regressions"] == 0
