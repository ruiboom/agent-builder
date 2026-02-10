"""Tests for GraphCompiler — compilation of validated graphs to LangGraph StateGraph."""

import uuid

import pytest

from scripts.core.graph.compiler import GraphCompiler
from scripts.core.graph.types import (
    ENTRY,
    EXIT,
    GraphNotValidatedError,
    ValidationError,
    ValidationResult,
)
from scripts.models.graph import Edge, Graph, Node
from scripts.storage.exceptions import EntityNotFoundError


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
        if self._raise_error:
            raise self._raise_error
        assert self._result is not None
        return self._result


class StubGraphRepository:
    """Stub repository that returns pre-configured graph data."""

    def __init__(self, graph: Graph | None = None) -> None:
        self._graph = graph

    def get_by_id(
        self, id: uuid.UUID, include_deleted: bool = False
    ) -> Graph | None:
        return self._graph


def _make_graph(
    nodes: list[tuple[uuid.UUID, str, str]],
    edges: list[tuple[uuid.UUID, uuid.UUID, str]],
) -> Graph:
    """Build a Graph with Node and Edge instances for testing."""
    graph_id = uuid.uuid4()
    graph = Graph.__new__(Graph)
    graph.id = graph_id
    graph.name = "test-graph"

    node_objects = []
    for node_id, name, node_type in nodes:
        node = Node.__new__(Node)
        node.id = node_id
        node.graph_id = graph_id
        node.name = name
        node.node_type = node_type
        node.configuration = {}
        node_objects.append(node)

    edge_objects = []
    for source_id, target_id, edge_type in edges:
        edge = Edge.__new__(Edge)
        edge.id = uuid.uuid4()
        edge.graph_id = graph_id
        edge.source_node_id = source_id
        edge.target_node_id = target_id
        edge.edge_type = edge_type
        edge.condition = None
        edge_objects.append(edge)

    graph.nodes = node_objects
    graph.edges = edge_objects
    return graph


class TestGraphCompiler:
    """Tests for GraphCompiler.compile method."""

    def test_compiles_valid_linear_graph_to_state_graph(self):
        """Test 2.1: Compiler produces a StateGraph from a valid linear graph."""
        entry_id = uuid.uuid4()
        a_id = uuid.uuid4()
        exit_id = uuid.uuid4()
        graph = _make_graph(
            nodes=[
                (entry_id, "entry", ENTRY),
                (a_id, "A", "llm_call"),
                (exit_id, "exit", EXIT),
            ],
            edges=[
                (entry_id, a_id, "unconditional"),
                (a_id, exit_id, "unconditional"),
            ],
        )
        validator = StubValidator(
            result=ValidationResult(is_valid=True, errors=[])
        )
        repo = StubGraphRepository(graph)
        compiler = GraphCompiler(validator, repo)  # type: ignore[arg-type]

        result = compiler.compile(graph.id)

        # Should return a LangGraph StateGraph object
        assert result is not None

    def test_compiles_branching_graph_with_conditional_edges(self):
        """Test 2.2: Compiler produces a StateGraph with conditional routing."""
        entry_id = uuid.uuid4()
        a_id = uuid.uuid4()
        b_id = uuid.uuid4()
        c_id = uuid.uuid4()
        exit_id = uuid.uuid4()

        graph_id = uuid.uuid4()
        graph = Graph.__new__(Graph)
        graph.id = graph_id
        graph.name = "branching-graph"

        nodes = []
        for nid, name, ntype in [
            (entry_id, "entry", ENTRY),
            (a_id, "A", "llm_call"),
            (b_id, "B", "llm_call"),
            (c_id, "C", "llm_call"),
            (exit_id, "exit", EXIT),
        ]:
            node = Node.__new__(Node)
            node.id = nid
            node.graph_id = graph_id
            node.name = name
            node.node_type = ntype
            node.configuration = {}
            nodes.append(node)

        edges = []
        # entry -> A (unconditional)
        e1 = Edge.__new__(Edge)
        e1.id = uuid.uuid4()
        e1.graph_id = graph_id
        e1.source_node_id = entry_id
        e1.target_node_id = a_id
        e1.edge_type = "unconditional"
        e1.condition = None
        edges.append(e1)

        # A -> B (conditional: true)
        e2 = Edge.__new__(Edge)
        e2.id = uuid.uuid4()
        e2.graph_id = graph_id
        e2.source_node_id = a_id
        e2.target_node_id = b_id
        e2.edge_type = "conditional"
        e2.condition = "true"
        edges.append(e2)

        # A -> C (conditional: false)
        e3 = Edge.__new__(Edge)
        e3.id = uuid.uuid4()
        e3.graph_id = graph_id
        e3.source_node_id = a_id
        e3.target_node_id = c_id
        e3.edge_type = "conditional"
        e3.condition = "false"
        edges.append(e3)

        # B -> exit
        e4 = Edge.__new__(Edge)
        e4.id = uuid.uuid4()
        e4.graph_id = graph_id
        e4.source_node_id = b_id
        e4.target_node_id = exit_id
        e4.edge_type = "unconditional"
        e4.condition = None
        edges.append(e4)

        # C -> exit
        e5 = Edge.__new__(Edge)
        e5.id = uuid.uuid4()
        e5.graph_id = graph_id
        e5.source_node_id = c_id
        e5.target_node_id = exit_id
        e5.edge_type = "unconditional"
        e5.condition = None
        edges.append(e5)

        graph.nodes = nodes
        graph.edges = edges

        validator = StubValidator(
            result=ValidationResult(is_valid=True, errors=[])
        )
        repo = StubGraphRepository(graph)
        compiler = GraphCompiler(validator, repo)  # type: ignore[arg-type]

        result = compiler.compile(graph.id)

        assert result is not None

    def test_refuses_to_compile_unvalidated_graph(self):
        """Test 2.3: Compiler raises GraphNotValidatedError when validation fails."""
        validator = StubValidator(
            result=ValidationResult(
                is_valid=False,
                errors=[ValidationError("missing_entry", "No entry node", [])],
            )
        )
        repo = StubGraphRepository(None)
        compiler = GraphCompiler(validator, repo)  # type: ignore[arg-type]

        with pytest.raises(GraphNotValidatedError):
            compiler.compile(uuid.uuid4())

    def test_raises_entity_not_found_for_nonexistent_graph(self):
        """Test 2.4: Compiler propagates EntityNotFoundError from validator."""
        validator = StubValidator(
            raise_error=EntityNotFoundError("Graph not found")
        )
        repo = StubGraphRepository(None)
        compiler = GraphCompiler(validator, repo)  # type: ignore[arg-type]

        with pytest.raises(EntityNotFoundError):
            compiler.compile(uuid.uuid4())
