"""Shared test stubs for Layer 2 graph tests."""

import uuid
from types import SimpleNamespace
from typing import Any

from scripts.core.graph.types import ValidationResult


class StubGraphRepository:
    """Stub repository that returns pre-configured graph data."""

    def __init__(self, graph: Any = None) -> None:
        self._graph = graph

    def get_by_id(self, id: uuid.UUID, include_deleted: bool = False) -> Any:
        return self._graph


class StubValidator:
    """Stub validator that returns a pre-configured result."""

    def __init__(
        self,
        result: ValidationResult | None = None,
        raise_error: Exception | None = None,
    ) -> None:
        self._result = result
        self._raise_error = raise_error

    def validate(self, graph_id: uuid.UUID) -> ValidationResult:
        """Return pre-configured result or raise pre-configured error."""
        if self._raise_error:
            raise self._raise_error
        assert self._result is not None
        return self._result


def make_graph(
    nodes: list[tuple[uuid.UUID, str, str]],
    edges: (
        list[tuple[uuid.UUID, uuid.UUID, str]]
        | list[tuple[uuid.UUID, uuid.UUID, str, str | None]]
    ),
) -> SimpleNamespace:
    """Build a stub graph with node and edge objects for testing.

    nodes: list of (id, name, node_type) tuples
    edges: list of (source_node_id, target_node_id, edge_type) or
           (source_node_id, target_node_id, edge_type, condition) tuples
    """
    graph_id = uuid.uuid4()

    node_objects = [
        SimpleNamespace(
            id=nid,
            graph_id=graph_id,
            name=name,
            node_type=ntype,
            configuration={},
            deleted_at=None,
        )
        for nid, name, ntype in nodes
    ]

    edge_objects = []
    for edge in edges:
        if len(edge) == 3:
            src, tgt, etype = edge  # type: ignore[misc]
            cond = None
        else:
            src, tgt, etype, cond = edge  # type: ignore[misc]
        edge_objects.append(
            SimpleNamespace(
                id=uuid.uuid4(),
                graph_id=graph_id,
                source_node_id=src,
                target_node_id=tgt,
                edge_type=etype,
                condition=cond,
                deleted_at=None,
            )
        )

    return SimpleNamespace(
        id=graph_id, name="test-graph", nodes=node_objects, edges=edge_objects
    )
