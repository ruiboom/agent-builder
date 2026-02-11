"""Tests for TestResult router."""

import uuid
from datetime import UTC, datetime
from types import SimpleNamespace
from typing import Any

from fastapi.testclient import TestClient
from scripts.api.main import create_app


def _make_test_run(
    run_id: uuid.UUID | None = None,
    status: str = "completed",
) -> SimpleNamespace:
    return SimpleNamespace(
        id=run_id or uuid.uuid4(),
        test_set_id=uuid.uuid4(),
        agent_id=uuid.uuid4(),
        status=status,
        started_at=datetime.now(UTC),
        completed_at=datetime.now(UTC),
        created_at=datetime.now(UTC),
        updated_at=datetime.now(UTC),
        deleted_at=None,
    )


def _make_test_result(
    result_id: uuid.UUID | None = None,
    test_run_id: uuid.UUID | None = None,
) -> SimpleNamespace:
    return SimpleNamespace(
        id=result_id or uuid.uuid4(),
        test_run_id=test_run_id or uuid.uuid4(),
        test_case_id=uuid.uuid4(),
        status="passed",
        scores={"exact_match": 1.0},
        transcript=[{"role": "user", "content": "hi"}],
        created_at=datetime.now(UTC),
        updated_at=datetime.now(UTC),
        deleted_at=None,
    )


class StubTestRunRepo:
    """Stub TestRunRepository for result tests."""

    def __init__(self, runs: list[Any] | None = None) -> None:
        self._runs = {r.id: r for r in (runs or [])}

    def get_by_id(self, id: uuid.UUID, include_deleted: bool = False) -> Any:
        return self._runs.get(id)


class StubTestResultRepo:
    """Stub TestResultRepository for result tests."""

    def __init__(self, results: list[Any] | None = None) -> None:
        self._results = {r.id: r for r in (results or [])}

    def get_by_id(self, id: uuid.UUID, include_deleted: bool = False) -> Any:
        return self._results.get(id)

    def list_by_run_id(self, test_run_id: uuid.UUID) -> list[Any]:
        return [r for r in self._results.values() if r.test_run_id == test_run_id]


def _create_test_client(
    test_run_repo: StubTestRunRepo | None = None,
    test_result_repo: StubTestResultRepo | None = None,
) -> TestClient:
    app = create_app()

    from scripts.api.dependencies import get_test_result_repo, get_test_run_repo

    if test_run_repo is not None:
        app.dependency_overrides[get_test_run_repo] = lambda: test_run_repo
    if test_result_repo is not None:
        app.dependency_overrides[get_test_result_repo] = lambda: test_result_repo

    return TestClient(app)


class TestTestResultList:
    """GET /api/test-runs/{run_id}/results."""

    def test_returns_results_for_run(self):
        run = _make_test_run()
        results = [_make_test_result(test_run_id=run.id) for _ in range(3)]
        run_repo = StubTestRunRepo(runs=[run])
        result_repo = StubTestResultRepo(results=results)
        client = _create_test_client(run_repo, result_repo)

        response = client.get(f"/api/test-runs/{run.id}/results")

        assert response.status_code == 200
        body = response.json()
        assert body["total"] == 3

    def test_returns_404_if_run_not_found(self):
        run_repo = StubTestRunRepo()
        result_repo = StubTestResultRepo()
        client = _create_test_client(run_repo, result_repo)

        response = client.get(f"/api/test-runs/{uuid.uuid4()}/results")

        assert response.status_code == 404


class TestTestResultDetail:
    """GET /api/test-results/{id}."""

    def test_returns_result_detail(self):
        result = _make_test_result()
        result_repo = StubTestResultRepo(results=[result])
        client = _create_test_client(test_result_repo=result_repo)

        response = client.get(f"/api/test-results/{result.id}")

        assert response.status_code == 200
        assert response.json()["status"] == "passed"

    def test_returns_404_for_missing(self):
        result_repo = StubTestResultRepo()
        client = _create_test_client(test_result_repo=result_repo)

        response = client.get(f"/api/test-results/{uuid.uuid4()}")

        assert response.status_code == 404
