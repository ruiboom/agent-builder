"""Tests for Evaluator listing router."""

from fastapi.testclient import TestClient
from scripts.api.main import create_app


def _create_test_client() -> TestClient:
    app = create_app()

    from scripts.api.dependencies import get_evaluator_registry

    registry = {
        "exact_match": object(),
        "contains": object(),
    }
    app.dependency_overrides[get_evaluator_registry] = lambda: registry

    return TestClient(app)


class TestEvaluatorList:
    """GET /api/evaluators."""

    def test_returns_evaluator_list(self):
        client = _create_test_client()

        response = client.get("/api/evaluators")

        assert response.status_code == 200
        body = response.json()
        assert body["total"] == 2
        names = [e["name"] for e in body["items"]]
        assert "exact_match" in names
        assert "contains" in names

    def test_evaluators_have_descriptions(self):
        client = _create_test_client()

        response = client.get("/api/evaluators")

        body = response.json()
        for item in body["items"]:
            assert "description" in item
            assert len(item["description"]) > 0
