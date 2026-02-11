"""Tests for TestSet CRUD router."""

import uuid
from datetime import UTC, datetime
from types import SimpleNamespace
from typing import Any

from fastapi.testclient import TestClient
from scripts.api.main import create_app


def _make_test_set(
    name: str = "test-set",
    description: str | None = "A test set",
    agent_id: uuid.UUID | None = None,
    test_set_id: uuid.UUID | None = None,
) -> SimpleNamespace:
    """Create a stub test set object."""
    return SimpleNamespace(
        id=test_set_id or uuid.uuid4(),
        agent_id=agent_id or uuid.uuid4(),
        name=name,
        description=description,
        created_at=datetime.now(UTC),
        updated_at=datetime.now(UTC),
        deleted_at=None,
        test_cases=[],
    )


class StubTestingRepo:
    """Stub TestingRepository for API tests."""

    def __init__(self, test_sets: list[Any] | None = None) -> None:
        self._test_sets = {ts.id: ts for ts in (test_sets or [])}

    def create(self, **kwargs: Any) -> Any:
        ts = _make_test_set(**kwargs)
        self._test_sets[ts.id] = ts
        return ts

    def get_by_id(self, id: uuid.UUID, include_deleted: bool = False) -> Any:
        return self._test_sets.get(id)

    def list(
        self,
        limit: int | None = None,
        offset: int | None = None,
        include_deleted: bool = False,
    ) -> list[Any]:
        items = [ts for ts in self._test_sets.values() if ts.deleted_at is None]
        if offset:
            items = items[offset:]
        if limit:
            items = items[:limit]
        return items

    def update(self, id: uuid.UUID, **kwargs: Any) -> Any:
        ts = self._test_sets.get(id)
        if ts is None:
            from scripts.storage.exceptions import EntityNotFoundError

            raise EntityNotFoundError(f"TestSet not found: {id}")
        for key, value in kwargs.items():
            setattr(ts, key, value)
        return ts

    def soft_delete(self, id: uuid.UUID) -> Any:
        ts = self._test_sets.get(id)
        if ts is None:
            from scripts.storage.exceptions import EntityNotFoundError

            raise EntityNotFoundError(f"TestSet not found: {id}")
        ts.deleted_at = datetime.now(UTC)
        return ts


def _create_test_client(testing_repo: StubTestingRepo | None = None) -> TestClient:
    """Create a TestClient with dependency overrides."""
    app = create_app()

    if testing_repo is not None:
        from scripts.api.dependencies import get_testing_repo

        app.dependency_overrides[get_testing_repo] = lambda: testing_repo

    return TestClient(app)


class TestTestSetCreate:
    """POST /api/test-sets."""

    def test_creates_test_set_returns_201(self):
        repo = StubTestingRepo()
        client = _create_test_client(repo)

        response = client.post(
            "/api/test-sets",
            json={
                "agent_id": str(uuid.uuid4()),
                "name": "my-set",
                "description": "A test set",
            },
        )

        assert response.status_code == 201
        body = response.json()
        assert body["name"] == "my-set"
        assert "id" in body

    def test_rejects_empty_name(self):
        repo = StubTestingRepo()
        client = _create_test_client(repo)

        response = client.post(
            "/api/test-sets",
            json={"agent_id": str(uuid.uuid4()), "name": ""},
        )

        assert response.status_code == 422


class TestTestSetList:
    """GET /api/test-sets."""

    def test_returns_paginated_list(self):
        test_sets = [_make_test_set(name=f"set-{i}") for i in range(3)]
        repo = StubTestingRepo(test_sets=test_sets)
        client = _create_test_client(repo)

        response = client.get("/api/test-sets")

        assert response.status_code == 200
        body = response.json()
        assert body["total"] == 3
        assert len(body["items"]) == 3

    def test_respects_pagination_params(self):
        test_sets = [_make_test_set(name=f"set-{i}") for i in range(5)]
        repo = StubTestingRepo(test_sets=test_sets)
        client = _create_test_client(repo)

        response = client.get("/api/test-sets?limit=2&offset=1")

        assert response.status_code == 200
        body = response.json()
        assert len(body["items"]) == 2


class TestTestSetDetail:
    """GET /api/test-sets/{id}."""

    def test_returns_test_set_detail(self):
        ts = _make_test_set(name="detail-set")
        repo = StubTestingRepo(test_sets=[ts])
        client = _create_test_client(repo)

        response = client.get(f"/api/test-sets/{ts.id}")

        assert response.status_code == 200
        assert response.json()["name"] == "detail-set"

    def test_returns_404_for_missing(self):
        repo = StubTestingRepo()
        client = _create_test_client(repo)

        response = client.get(f"/api/test-sets/{uuid.uuid4()}")

        assert response.status_code == 404


class TestTestSetUpdate:
    """PUT /api/test-sets/{id}."""

    def test_updates_test_set(self):
        ts = _make_test_set(name="old-name")
        repo = StubTestingRepo(test_sets=[ts])
        client = _create_test_client(repo)

        response = client.put(
            f"/api/test-sets/{ts.id}",
            json={"name": "new-name"},
        )

        assert response.status_code == 200
        assert response.json()["name"] == "new-name"

    def test_returns_404_for_missing(self):
        repo = StubTestingRepo()
        client = _create_test_client(repo)

        response = client.put(
            f"/api/test-sets/{uuid.uuid4()}",
            json={"name": "new-name"},
        )

        assert response.status_code == 404


class TestTestSetDelete:
    """DELETE /api/test-sets/{id}."""

    def test_soft_deletes_test_set(self):
        ts = _make_test_set(name="delete-me")
        repo = StubTestingRepo(test_sets=[ts])
        client = _create_test_client(repo)

        response = client.delete(f"/api/test-sets/{ts.id}")

        assert response.status_code == 200
