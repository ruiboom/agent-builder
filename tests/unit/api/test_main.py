"""Tests for FastAPI app and exception handlers."""

from fastapi.testclient import TestClient
from scripts.api.main import create_app
from scripts.core.graph.types import GraphNotValidatedError
from scripts.storage.exceptions import (
    DuplicateEntityError,
    EntityNotFoundError,
    ForeignKeyViolationError,
)


class TestHealthEndpoint:
    """Test 4.1: App serves health endpoint."""

    def test_health_returns_ok(self):
        app = create_app()
        client = TestClient(app)

        response = client.get("/api/health")

        assert response.status_code == 200
        assert response.json() == {"status": "ok"}


class TestExceptionHandlers:
    """Tests 4.2-4.6: Domain exceptions map to HTTP status codes."""

    def test_entity_not_found_maps_to_404(self):
        """Test 4.2: EntityNotFoundError → 404."""
        from fastapi import FastAPI
        from scripts.api.exceptions import register_exception_handlers

        app = FastAPI()
        register_exception_handlers(app)

        @app.get("/test")
        def _endpoint():
            raise EntityNotFoundError("Agent not found")

        client = TestClient(app, raise_server_exceptions=False)
        response = client.get("/test")

        assert response.status_code == 404
        body = response.json()
        assert body["error_type"] == "not_found"
        assert "Agent not found" in body["detail"]

    def test_duplicate_entity_maps_to_409(self):
        """Test 4.3: DuplicateEntityError → 409."""
        from fastapi import FastAPI
        from scripts.api.exceptions import register_exception_handlers

        app = FastAPI()
        register_exception_handlers(app)

        @app.get("/test")
        def _endpoint():
            raise DuplicateEntityError("Name already exists")

        client = TestClient(app, raise_server_exceptions=False)
        response = client.get("/test")

        assert response.status_code == 409
        body = response.json()
        assert body["error_type"] == "duplicate"

    def test_foreign_key_violation_maps_to_409(self):
        """Test 4.4: ForeignKeyViolationError → 409."""
        from fastapi import FastAPI
        from scripts.api.exceptions import register_exception_handlers

        app = FastAPI()
        register_exception_handlers(app)

        @app.get("/test")
        def _endpoint():
            raise ForeignKeyViolationError("Referenced entity missing")

        client = TestClient(app, raise_server_exceptions=False)
        response = client.get("/test")

        assert response.status_code == 409
        body = response.json()
        assert body["error_type"] == "foreign_key"

    def test_graph_not_validated_maps_to_422(self):
        """Test 4.5: GraphNotValidatedError → 422."""
        from fastapi import FastAPI
        from scripts.api.exceptions import register_exception_handlers

        app = FastAPI()
        register_exception_handlers(app)

        @app.get("/test")
        def _endpoint():
            raise GraphNotValidatedError("Graph not validated")

        client = TestClient(app, raise_server_exceptions=False)
        response = client.get("/test")

        assert response.status_code == 422
        assert "Graph not validated" in response.json()["detail"]

    def test_runtime_error_maps_to_502(self):
        """Test 4.6: RuntimeError → 502."""
        from fastapi import FastAPI
        from scripts.api.exceptions import register_exception_handlers

        app = FastAPI()
        register_exception_handlers(app)

        @app.get("/test")
        def _endpoint():
            raise RuntimeError("LLM provider error")

        client = TestClient(app, raise_server_exceptions=False)
        response = client.get("/test")

        assert response.status_code == 502
        body = response.json()
        assert body["error_type"] == "execution_error"

    def test_unhandled_exception_returns_500(self):
        """Test 4.7: Generic exception → 500."""
        from fastapi import FastAPI
        from scripts.api.exceptions import register_exception_handlers

        app = FastAPI()
        register_exception_handlers(app)

        @app.get("/test")
        def _endpoint():
            raise TypeError("Something broke")

        client = TestClient(app, raise_server_exceptions=False)
        response = client.get("/test")

        assert response.status_code == 500
        assert "Internal server error" in response.json()["detail"]
