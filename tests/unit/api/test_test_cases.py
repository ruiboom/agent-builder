"""Tests for TestCase CRUD + generation router."""

import uuid
from datetime import UTC, datetime
from types import SimpleNamespace
from typing import Any

from fastapi.testclient import TestClient
from scripts.api.main import create_app


def _make_test_set(
    name: str = "test-set",
    test_set_id: uuid.UUID | None = None,
    test_cases: list[Any] | None = None,
) -> SimpleNamespace:
    return SimpleNamespace(
        id=test_set_id or uuid.uuid4(),
        agent_id=uuid.uuid4(),
        name=name,
        description=None,
        created_at=datetime.now(UTC),
        updated_at=datetime.now(UTC),
        deleted_at=None,
        test_cases=test_cases or [],
    )


def _make_test_case(
    name: str = "case-1",
    test_set_id: uuid.UUID | None = None,
    test_case_id: uuid.UUID | None = None,
    turns: list[dict[str, Any]] | None = None,
) -> SimpleNamespace:
    return SimpleNamespace(
        id=test_case_id or uuid.uuid4(),
        test_set_id=test_set_id or uuid.uuid4(),
        name=name,
        turns=turns or [{"role": "user", "content": "hi"}],
        created_at=datetime.now(UTC),
        updated_at=datetime.now(UTC),
        deleted_at=None,
    )


class StubTestingRepo:
    """Stub TestingRepository for test case tests."""

    def __init__(self, test_sets: list[Any] | None = None) -> None:
        self._test_sets = {ts.id: ts for ts in (test_sets or [])}

    def get_by_id(self, id: uuid.UUID, include_deleted: bool = False) -> Any:
        return self._test_sets.get(id)


class StubTestCaseRepo:
    """Stub TestCaseRepository for API tests."""

    def __init__(self, test_cases: list[Any] | None = None) -> None:
        self._cases = {tc.id: tc for tc in (test_cases or [])}

    def create(self, **kwargs: Any) -> Any:
        tc = _make_test_case(**kwargs)
        self._cases[tc.id] = tc
        return tc

    def get_by_id(self, id: uuid.UUID, include_deleted: bool = False) -> Any:
        return self._cases.get(id)

    def update(self, id: uuid.UUID, **kwargs: Any) -> Any:
        tc = self._cases.get(id)
        if tc is None:
            from scripts.storage.exceptions import EntityNotFoundError

            raise EntityNotFoundError(f"TestCase not found: {id}")
        for key, value in kwargs.items():
            setattr(tc, key, value)
        return tc

    def soft_delete(self, id: uuid.UUID) -> Any:
        tc = self._cases.get(id)
        if tc is None:
            from scripts.storage.exceptions import EntityNotFoundError

            raise EntityNotFoundError(f"TestCase not found: {id}")
        tc.deleted_at = datetime.now(UTC)
        return tc


class StubTestSetGenerator:
    """Stub TestSetGenerator for API tests."""

    def __init__(self, result: list[Any] | None = None) -> None:
        self._result = result or []

    def generate(
        self,
        test_set_id: uuid.UUID,
        template: str,
        personas: list[Any],
    ) -> list[Any]:
        return self._result


def _create_test_client(
    testing_repo: StubTestingRepo | None = None,
    test_case_repo: StubTestCaseRepo | None = None,
    generator: StubTestSetGenerator | None = None,
) -> TestClient:
    app = create_app()

    from scripts.api.dependencies import (
        get_test_case_repo,
        get_test_set_generator,
        get_testing_repo,
    )

    if testing_repo is not None:
        app.dependency_overrides[get_testing_repo] = lambda: testing_repo
    if test_case_repo is not None:
        app.dependency_overrides[get_test_case_repo] = lambda: test_case_repo
    if generator is not None:
        app.dependency_overrides[get_test_set_generator] = lambda: generator

    return TestClient(app)


class TestTestCaseCreate:
    """POST /api/test-sets/{ts_id}/test-cases."""

    def test_creates_test_case_returns_201(self):
        ts = _make_test_set()
        testing_repo = StubTestingRepo(test_sets=[ts])
        test_case_repo = StubTestCaseRepo()
        client = _create_test_client(testing_repo, test_case_repo)

        response = client.post(
            f"/api/test-sets/{ts.id}/test-cases",
            json={
                "name": "case-1",
                "turns": [{"role": "user", "content": "hello"}],
            },
        )

        assert response.status_code == 201
        body = response.json()
        assert body["name"] == "case-1"

    def test_returns_404_if_test_set_not_found(self):
        testing_repo = StubTestingRepo()
        test_case_repo = StubTestCaseRepo()
        client = _create_test_client(testing_repo, test_case_repo)

        response = client.post(
            f"/api/test-sets/{uuid.uuid4()}/test-cases",
            json={
                "name": "case-1",
                "turns": [{"role": "user", "content": "hello"}],
            },
        )

        assert response.status_code == 404


class TestTestCaseList:
    """GET /api/test-sets/{ts_id}/test-cases."""

    def test_returns_cases_for_test_set(self):
        cases = [_make_test_case(name=f"case-{i}") for i in range(3)]
        ts = _make_test_set(test_cases=cases)
        testing_repo = StubTestingRepo(test_sets=[ts])
        client = _create_test_client(testing_repo)

        response = client.get(f"/api/test-sets/{ts.id}/test-cases")

        assert response.status_code == 200
        body = response.json()
        assert body["total"] == 3

    def test_returns_404_if_test_set_not_found(self):
        testing_repo = StubTestingRepo()
        client = _create_test_client(testing_repo)

        response = client.get(f"/api/test-sets/{uuid.uuid4()}/test-cases")

        assert response.status_code == 404


class TestTestCaseDetail:
    """GET /api/test-cases/{id}."""

    def test_returns_test_case_detail(self):
        tc = _make_test_case(name="detail-case")
        test_case_repo = StubTestCaseRepo(test_cases=[tc])
        client = _create_test_client(test_case_repo=test_case_repo)

        response = client.get(f"/api/test-cases/{tc.id}")

        assert response.status_code == 200
        assert response.json()["name"] == "detail-case"

    def test_returns_404_for_missing(self):
        test_case_repo = StubTestCaseRepo()
        client = _create_test_client(test_case_repo=test_case_repo)

        response = client.get(f"/api/test-cases/{uuid.uuid4()}")

        assert response.status_code == 404


class TestTestCaseUpdate:
    """PUT /api/test-cases/{id}."""

    def test_updates_test_case(self):
        tc = _make_test_case(name="old-name")
        test_case_repo = StubTestCaseRepo(test_cases=[tc])
        client = _create_test_client(test_case_repo=test_case_repo)

        response = client.put(
            f"/api/test-cases/{tc.id}",
            json={"name": "new-name"},
        )

        assert response.status_code == 200
        assert response.json()["name"] == "new-name"


class TestTestCaseDelete:
    """DELETE /api/test-cases/{id}."""

    def test_soft_deletes_test_case(self):
        tc = _make_test_case(name="delete-me")
        test_case_repo = StubTestCaseRepo(test_cases=[tc])
        client = _create_test_client(test_case_repo=test_case_repo)

        response = client.delete(f"/api/test-cases/{tc.id}")

        assert response.status_code == 200


class TestTestCaseGenerate:
    """POST /api/test-sets/{ts_id}/generate."""

    def test_generates_test_cases_returns_201(self):
        ts = _make_test_set()
        cases = [_make_test_case(test_set_id=ts.id, name="Generated: Alice")]
        testing_repo = StubTestingRepo(test_sets=[ts])
        generator = StubTestSetGenerator(result=cases)
        client = _create_test_client(testing_repo=testing_repo, generator=generator)

        response = client.post(
            f"/api/test-sets/{ts.id}/generate",
            json={
                "template": '[{"role": "user", "content": "Hi {{ persona.name }}"}]',
                "personas": [
                    {"name": "Alice", "traits": ["friendly"], "style": "casual"}
                ],
            },
        )

        assert response.status_code == 201
        body = response.json()
        assert body["total"] == 1

    def test_returns_404_if_test_set_not_found(self):
        testing_repo = StubTestingRepo()
        generator = StubTestSetGenerator()
        client = _create_test_client(testing_repo=testing_repo, generator=generator)

        response = client.post(
            f"/api/test-sets/{uuid.uuid4()}/generate",
            json={
                "template": "hello",
                "personas": [{"name": "Alice", "traits": [], "style": "formal"}],
            },
        )

        assert response.status_code == 404
