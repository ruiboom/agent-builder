"""Tests for Node and Edge CRUD routers."""

import uuid
from datetime import UTC, datetime
from types import SimpleNamespace
from typing import Any

from fastapi.testclient import TestClient
from scripts.api.main import create_app


def _make_node(
    graph_id: uuid.UUID | None = None,
    name: str = "test-node",
    node_type: str = "entry",
    node_id: uuid.UUID | None = None,
) -> SimpleNamespace:
    return SimpleNamespace(
        id=node_id or uuid.uuid4(),
        graph_id=graph_id or uuid.uuid4(),
        name=name,
        node_type=node_type,
        configuration={},
        position_x=None,
        position_y=None,
        created_at=datetime.now(UTC),
        updated_at=datetime.now(UTC),
        deleted_at=None,
    )


def _make_edge(
    graph_id: uuid.UUID | None = None,
    source_node_id: uuid.UUID | None = None,
    target_node_id: uuid.UUID | None = None,
    edge_type: str = "unconditional",
    edge_id: uuid.UUID | None = None,
) -> SimpleNamespace:
    return SimpleNamespace(
        id=edge_id or uuid.uuid4(),
        graph_id=graph_id or uuid.uuid4(),
        source_node_id=source_node_id or uuid.uuid4(),
        target_node_id=target_node_id or uuid.uuid4(),
        edge_type=edge_type,
        condition=None,
        created_at=datetime.now(UTC),
        updated_at=datetime.now(UTC),
        deleted_at=None,
    )


class StubNodeRepo:
    def __init__(self, nodes: list[Any] | None = None) -> None:
        self._nodes = {n.id: n for n in (nodes or [])}

    def create(self, **kwargs: Any) -> Any:
        node = _make_node(**kwargs)
        self._nodes[node.id] = node
        return node

    def get_by_id(self, id: uuid.UUID, include_deleted: bool = False) -> Any:
        return self._nodes.get(id)

    def list(self, limit=None, offset=None, include_deleted=False) -> list:
        return list(self._nodes.values())

    def list_by_graph(self, graph_id: uuid.UUID) -> list:
        return [
            n
            for n in self._nodes.values()
            if n.graph_id == graph_id and n.deleted_at is None
        ]

    def update(self, id: uuid.UUID, **kwargs: Any) -> Any:
        node = self._nodes.get(id)
        if node:
            for k, v in kwargs.items():
                setattr(node, k, v)
        return node

    def soft_delete(self, id: uuid.UUID) -> Any:
        node = self._nodes.get(id)
        if node:
            node.deleted_at = datetime.now(UTC)
        return node


class StubEdgeRepo:
    def __init__(self, edges: list[Any] | None = None) -> None:
        self._edges = {e.id: e for e in (edges or [])}

    def create(self, **kwargs: Any) -> Any:
        edge = _make_edge(**kwargs)
        self._edges[edge.id] = edge
        return edge

    def get_by_id(self, id: uuid.UUID, include_deleted: bool = False) -> Any:
        return self._edges.get(id)

    def list(self, limit=None, offset=None, include_deleted=False) -> list:
        return list(self._edges.values())

    def list_by_graph(self, graph_id: uuid.UUID) -> list:
        return [
            e
            for e in self._edges.values()
            if e.graph_id == graph_id and e.deleted_at is None
        ]

    def soft_delete(self, id: uuid.UUID) -> Any:
        edge = self._edges.get(id)
        if edge:
            edge.deleted_at = datetime.now(UTC)
        return edge


def _create_test_client(node_repo=None, edge_repo=None) -> TestClient:
    app = create_app()

    if node_repo is not None:
        from scripts.api.dependencies import get_node_repo

        app.dependency_overrides[get_node_repo] = lambda: node_repo

    if edge_repo is not None:
        from scripts.api.dependencies import get_edge_repo

        app.dependency_overrides[get_edge_repo] = lambda: edge_repo

    return TestClient(app)


class TestNodeCRUD:
    """Tests 7.1-7.4: Node endpoints."""

    def test_creates_node_returns_201(self):
        """Test 7.1: POST /api/graphs/{graph_id}/nodes creates node."""
        repo = StubNodeRepo()
        client = _create_test_client(node_repo=repo)
        graph_id = uuid.uuid4()

        response = client.post(
            f"/api/graphs/{graph_id}/nodes",
            json={
                "name": "llm-node",
                "node_type": "entry",
                "configuration": {},
            },
        )

        assert response.status_code == 201
        assert response.json()["name"] == "llm-node"

    def test_lists_nodes_for_graph(self):
        """Test 7.2: GET /api/graphs/{graph_id}/nodes lists nodes."""
        graph_id = uuid.uuid4()
        nodes = [_make_node(graph_id=graph_id, name=f"node-{i}") for i in range(3)]
        repo = StubNodeRepo(nodes=nodes)
        client = _create_test_client(node_repo=repo)

        response = client.get(f"/api/graphs/{graph_id}/nodes")

        assert response.status_code == 200
        assert len(response.json()) == 3

    def test_updates_node(self):
        """Test 7.3: PUT /api/nodes/{id} updates node."""
        node = _make_node(name="old-name")
        repo = StubNodeRepo(nodes=[node])
        client = _create_test_client(node_repo=repo)

        response = client.put(
            f"/api/nodes/{node.id}",
            json={"name": "updated-node"},
        )

        assert response.status_code == 200
        assert response.json()["name"] == "updated-node"

    def test_soft_deletes_node(self):
        """Test 7.4: DELETE /api/nodes/{id} soft-deletes."""
        node = _make_node()
        repo = StubNodeRepo(nodes=[node])
        client = _create_test_client(node_repo=repo)

        response = client.delete(f"/api/nodes/{node.id}")

        assert response.status_code == 200


class TestEdgeCRUD:
    """Tests 7.5-7.7: Edge endpoints."""

    def test_creates_edge_returns_201(self):
        """Test 7.5: POST /api/graphs/{graph_id}/edges creates edge."""
        repo = StubEdgeRepo()
        client = _create_test_client(edge_repo=repo)
        graph_id = uuid.uuid4()

        response = client.post(
            f"/api/graphs/{graph_id}/edges",
            json={
                "source_node_id": str(uuid.uuid4()),
                "target_node_id": str(uuid.uuid4()),
                "edge_type": "unconditional",
            },
        )

        assert response.status_code == 201

    def test_lists_edges_for_graph(self):
        """Test 7.6: GET /api/graphs/{graph_id}/edges lists edges."""
        graph_id = uuid.uuid4()
        edges = [_make_edge(graph_id=graph_id) for _ in range(2)]
        repo = StubEdgeRepo(edges=edges)
        client = _create_test_client(edge_repo=repo)

        response = client.get(f"/api/graphs/{graph_id}/edges")

        assert response.status_code == 200
        assert len(response.json()) == 2

    def test_soft_deletes_edge(self):
        """Test 7.7: DELETE /api/edges/{id} soft-deletes."""
        edge = _make_edge()
        repo = StubEdgeRepo(edges=[edge])
        client = _create_test_client(edge_repo=repo)

        response = client.delete(f"/api/edges/{edge.id}")

        assert response.status_code == 200
