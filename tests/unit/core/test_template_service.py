"""Tests for TemplateService."""

import uuid
from types import SimpleNamespace
from typing import Any
from unittest.mock import MagicMock

import pytest

from scripts.core.graph.template_service import TemplateNotFoundError, TemplateService
from scripts.storage.exceptions import EntityNotFoundError


def _make_graph_obj(graph_id: uuid.UUID | None = None) -> SimpleNamespace:
    return SimpleNamespace(
        id=graph_id or uuid.uuid4(),
        name="test-graph",
        deleted_at=None,
    )


def _make_node_obj(
    graph_id: uuid.UUID,
    name: str = "Old Node",
    node_type: str = "processing",
) -> SimpleNamespace:
    return SimpleNamespace(
        id=uuid.uuid4(),
        graph_id=graph_id,
        name=name,
        node_type=node_type,
        deleted_at=None,
    )


def _make_edge_obj(graph_id: uuid.UUID) -> SimpleNamespace:
    return SimpleNamespace(
        id=uuid.uuid4(),
        graph_id=graph_id,
        source_node_id=uuid.uuid4(),
        target_node_id=uuid.uuid4(),
        edge_type="unconditional",
        deleted_at=None,
    )


def _make_session(
    graph: Any = None,
    existing_nodes: list[Any] | None = None,
    existing_edges: list[Any] | None = None,
) -> MagicMock:
    """Create a mock session that simulates graph/node/edge queries."""
    session = MagicMock()
    nodes_added: list[Any] = []
    edges_added: list[Any] = []

    def track_add(obj: Any) -> None:
        # Identify by attributes since we can't import the models without PG
        if hasattr(obj, "node_type"):
            obj.id = uuid.uuid4()
            nodes_added.append(obj)
        elif hasattr(obj, "source_node_id"):
            obj.id = uuid.uuid4()
            edges_added.append(obj)

    session.add.side_effect = track_add
    session.flush.return_value = None

    def execute_side_effect(stmt: Any) -> Any:
        result = MagicMock()
        stmt_str = str(stmt)
        if "graphs" in stmt_str:
            result.scalar_one_or_none.return_value = graph
            return result
        elif "edges" in stmt_str:
            scalars = MagicMock()
            scalars.all.return_value = list(existing_edges or [])
            result.scalars.return_value = scalars
            return result
        elif "nodes" in stmt_str:
            scalars = MagicMock()
            scalars.all.return_value = list(existing_nodes or [])
            result.scalars.return_value = scalars
            return result
        result.scalar_one_or_none.return_value = None
        return result

    session.execute.side_effect = execute_side_effect
    session._nodes_added = nodes_added
    session._edges_added = edges_added
    return session


class TestApplyTemplate:
    """Tests for TemplateService.apply_template()."""

    def test_creates_nodes_from_blueprint(self):
        graph = _make_graph_obj()
        session = _make_session(graph=graph)
        service = TemplateService(session=session)

        result = service.apply_template(graph.id, "rag-chatbot")

        assert result["node_count"] == 4
        assert len(session._nodes_added) == 4
        names = {n.name for n in session._nodes_added}
        assert names == {"Entry", "Knowledge Retrieval", "Response Generation", "Exit"}

    def test_creates_edges_from_blueprint(self):
        graph = _make_graph_obj()
        session = _make_session(graph=graph)
        service = TemplateService(session=session)

        result = service.apply_template(graph.id, "rag-chatbot")

        assert result["edge_count"] == 3
        assert len(session._edges_added) == 3

    def test_sets_node_positions(self):
        graph = _make_graph_obj()
        session = _make_session(graph=graph)
        service = TemplateService(session=session)

        service.apply_template(graph.id, "simple-qa")

        node = session._nodes_added[0]
        assert node.position_x == 400.0
        assert node.position_y == 200.0

    def test_sets_node_types(self):
        graph = _make_graph_obj()
        session = _make_session(graph=graph)
        service = TemplateService(session=session)

        service.apply_template(graph.id, "simple-qa")

        node = session._nodes_added[0]
        assert node.node_type == "entry_exit"

    def test_creates_conditional_edges(self):
        graph = _make_graph_obj()
        session = _make_session(graph=graph)
        service = TemplateService(session=session)

        service.apply_template(graph.id, "router-agent")

        conditional = [e for e in session._edges_added if e.edge_type == "conditional"]
        assert len(conditional) == 2
        conditions = {e.condition for e in conditional}
        assert "route == 'A'" in conditions
        assert "route == 'B'" in conditions

    def test_soft_deletes_existing_nodes(self):
        graph = _make_graph_obj()
        old_node = _make_node_obj(graph.id)
        session = _make_session(graph=graph, existing_nodes=[old_node])
        service = TemplateService(session=session)

        service.apply_template(graph.id, "simple-qa")

        assert old_node.deleted_at is not None

    def test_soft_deletes_existing_edges(self):
        graph = _make_graph_obj()
        old_edge = _make_edge_obj(graph.id)
        session = _make_session(graph=graph, existing_edges=[old_edge])
        service = TemplateService(session=session)

        service.apply_template(graph.id, "simple-qa")

        assert old_edge.deleted_at is not None

    def test_raises_for_unknown_template(self):
        graph = _make_graph_obj()
        session = _make_session(graph=graph)
        service = TemplateService(session=session)

        with pytest.raises(TemplateNotFoundError, match="nonexistent"):
            service.apply_template(graph.id, "nonexistent")

    def test_raises_for_missing_graph(self):
        session = _make_session(graph=None)
        service = TemplateService(session=session)

        with pytest.raises(EntityNotFoundError):
            service.apply_template(uuid.uuid4(), "simple-qa")

    def test_multi_step_pipeline_creates_5_nodes_4_edges(self):
        graph = _make_graph_obj()
        session = _make_session(graph=graph)
        service = TemplateService(session=session)

        result = service.apply_template(graph.id, "multi-step-pipeline")

        assert result["node_count"] == 5
        assert result["edge_count"] == 4
        assert len(session._nodes_added) == 5
        assert len(session._edges_added) == 4

    def test_edges_reference_created_node_ids(self):
        graph = _make_graph_obj()
        session = _make_session(graph=graph)
        service = TemplateService(session=session)

        service.apply_template(graph.id, "rag-chatbot")

        created_node_ids = {n.id for n in session._nodes_added}
        for edge in session._edges_added:
            assert edge.source_node_id in created_node_ids
            assert edge.target_node_id in created_node_ids
