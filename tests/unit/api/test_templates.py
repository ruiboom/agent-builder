"""Tests for template API endpoints."""

import uuid
from datetime import UTC, datetime
from types import SimpleNamespace
from typing import Any
from unittest.mock import MagicMock

from fastapi.testclient import TestClient

from scripts.api.main import create_app
from scripts.core.graph.template_service import TemplateNotFoundError, TemplateService


def _stub_template_service(
    apply_result: dict[str, int] | None = None,
    apply_error: Exception | None = None,
) -> TemplateService:
    """Create a mock TemplateService."""
    service = MagicMock(spec=TemplateService)
    if apply_error:
        service.apply_template.side_effect = apply_error
    elif apply_result:
        service.apply_template.return_value = apply_result
    else:
        service.apply_template.return_value = {"node_count": 1, "edge_count": 0}
    return service


def _stub_graph_repo(graphs: list[Any] | None = None) -> Any:
    """Create a stub graph repo."""
    repo = MagicMock()
    _graphs = {g.id: g for g in (graphs or [])}

    def _create(**kwargs: Any) -> Any:
        g = SimpleNamespace(
            id=uuid.uuid4(),
            name=kwargs.get("name", "graph"),
            description=None,
            agent_id=kwargs.get("agent_id"),
            created_at=datetime.now(UTC),
            updated_at=datetime.now(UTC),
            deleted_at=None,
        )
        _graphs[g.id] = g
        return g

    repo.create = _create
    repo.get_by_id = lambda id, include_deleted=False: _graphs.get(id)
    return repo


def _stub_agent_repo(agents: list[Any] | None = None) -> Any:
    """Create a stub agent repo."""
    repo = MagicMock()
    _agents = {a.id: a for a in (agents or [])}

    def _create(**kwargs: Any) -> Any:
        a = SimpleNamespace(
            id=uuid.uuid4(),
            name=kwargs.get("name", "agent"),
            description=kwargs.get("description"),
            status=kwargs.get("status", "draft"),
            created_at=datetime.now(UTC),
            updated_at=datetime.now(UTC),
            deleted_at=None,
        )
        _agents[a.id] = a
        return a

    repo.create = _create
    repo.get_by_id = lambda id, include_deleted=False: _agents.get(id)
    return repo


def _create_test_client(
    template_service: Any = None,
    graph_repo: Any = None,
    agent_repo: Any = None,
) -> TestClient:
    """Create a TestClient with dependency overrides."""
    app = create_app()
    from scripts.api.dependencies import (
        get_agent_repo,
        get_graph_repo,
        get_template_service,
    )

    if template_service is not None:
        app.dependency_overrides[get_template_service] = lambda: template_service
    if graph_repo is not None:
        app.dependency_overrides[get_graph_repo] = lambda: graph_repo
    if agent_repo is not None:
        app.dependency_overrides[get_agent_repo] = lambda: agent_repo
    return TestClient(app)


class TestListTemplates:
    """GET /api/templates."""

    def test_returns_all_templates(self):
        client = _create_test_client()
        response = client.get("/api/templates")

        assert response.status_code == 200
        body = response.json()
        assert isinstance(body, list)
        assert len(body) == 5

    def test_returns_metadata_fields(self):
        client = _create_test_client()
        response = client.get("/api/templates")

        template = response.json()[0]
        assert "id" in template
        assert "name" in template
        assert "description" in template
        assert "category" in template

    def test_does_not_include_detail_fields(self):
        client = _create_test_client()
        response = client.get("/api/templates")

        template = response.json()[0]
        assert "nodes" not in template
        assert "edges" not in template
        assert "setup_guidance" not in template


class TestGetTemplateDetail:
    """GET /api/templates/{template_id}."""

    def test_returns_template_detail(self):
        client = _create_test_client()
        response = client.get("/api/templates/rag-chatbot")

        assert response.status_code == 200
        body = response.json()
        assert body["id"] == "rag-chatbot"
        assert body["name"] == "RAG Chatbot"
        assert "nodes" in body
        assert "edges" in body
        assert "setup_guidance" in body

    def test_includes_node_blueprints(self):
        client = _create_test_client()
        response = client.get("/api/templates/rag-chatbot")

        nodes = response.json()["nodes"]
        assert len(nodes) == 4
        assert nodes[0]["name"] == "Entry"
        assert nodes[0]["node_type"] == "entry"

    def test_includes_edge_blueprints(self):
        client = _create_test_client()
        response = client.get("/api/templates/rag-chatbot")

        edges = response.json()["edges"]
        assert len(edges) == 3
        assert edges[0]["source_node_name"] == "Entry"
        assert edges[0]["target_node_name"] == "Knowledge Retrieval"

    def test_returns_404_for_unknown_template(self):
        client = _create_test_client()
        response = client.get("/api/templates/nonexistent")

        assert response.status_code == 404


class TestApplyTemplateToGraph:
    """POST /api/graphs/{graph_id}/apply-template."""

    def test_applies_template_returns_result(self):
        service = _stub_template_service(
            apply_result={"node_count": 4, "edge_count": 3}
        )
        client = _create_test_client(template_service=service)

        response = client.post(
            f"/api/graphs/{uuid.uuid4()}/apply-template",
            json={"template_id": "rag-chatbot"},
        )

        assert response.status_code == 200
        body = response.json()
        assert body["status"] == "applied"
        assert body["node_count"] == 4
        assert body["edge_count"] == 3

    def test_returns_404_for_unknown_template(self):
        service = _stub_template_service(
            apply_error=TemplateNotFoundError("Template 'bad' not found")
        )
        client = _create_test_client(template_service=service)

        response = client.post(
            f"/api/graphs/{uuid.uuid4()}/apply-template",
            json={"template_id": "bad"},
        )

        assert response.status_code == 404


class TestCreateAgentWithTemplate:
    """POST /api/agents?template_id=..."""

    def test_creates_agent_with_template(self):
        service = _stub_template_service(
            apply_result={"node_count": 1, "edge_count": 0}
        )
        agent_repo = _stub_agent_repo()
        graph_repo = _stub_graph_repo()
        client = _create_test_client(
            template_service=service,
            agent_repo=agent_repo,
            graph_repo=graph_repo,
        )

        response = client.post(
            "/api/agents?template_id=simple-qa",
            json={"name": "my-agent", "description": "test"},
        )

        assert response.status_code == 201
        assert response.json()["name"] == "my-agent"
        service.apply_template.assert_called_once()

    def test_creates_agent_without_template(self):
        service = _stub_template_service()
        agent_repo = _stub_agent_repo()
        graph_repo = _stub_graph_repo()
        client = _create_test_client(
            template_service=service,
            agent_repo=agent_repo,
            graph_repo=graph_repo,
        )

        response = client.post(
            "/api/agents",
            json={"name": "plain-agent"},
        )

        assert response.status_code == 201
        service.apply_template.assert_not_called()
