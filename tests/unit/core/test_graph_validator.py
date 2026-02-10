"""Tests for GraphValidator — structural validation of agent graphs."""

import uuid

import pytest
from scripts.core.graph.types import ENTRY, ENTRY_EXIT, EXIT
from scripts.core.graph.validator import GraphValidator
from scripts.storage.exceptions import EntityNotFoundError

from tests.unit.core.stubs import StubGraphRepository, make_graph


class TestGraphValidatorErrors:
    """Tests for GraphValidator error detection."""

    def test_rejects_graph_with_no_entry_node(self):
        """Test 1.1: Validator returns invalid with missing_entry error."""
        n1 = uuid.uuid4()
        n2 = uuid.uuid4()
        graph = make_graph(
            nodes=[(n1, "node-a", "llm_call"), (n2, "node-b", "llm_call")],
            edges=[(n1, n2, "unconditional")],
        )
        repo = StubGraphRepository(graph)
        validator = GraphValidator(repo)  # type: ignore[arg-type]

        result = validator.validate(graph.id)

        assert result.is_valid is False
        error_types = [e.error_type for e in result.errors]
        assert "missing_entry" in error_types

    def test_rejects_graph_with_no_exit_node(self):
        """Test 1.2: Validator returns invalid with missing_exit error."""
        n1 = uuid.uuid4()
        n2 = uuid.uuid4()
        graph = make_graph(
            nodes=[(n1, "entry-node", ENTRY), (n2, "node-b", "llm_call")],
            edges=[(n1, n2, "unconditional")],
        )
        repo = StubGraphRepository(graph)
        validator = GraphValidator(repo)  # type: ignore[arg-type]

        result = validator.validate(graph.id)

        assert result.is_valid is False
        error_types = [e.error_type for e in result.errors]
        assert "missing_exit" in error_types

    def test_detects_orphan_nodes(self):
        """Test 1.3: Validator flags node with no incoming or outgoing edges."""
        entry_id = uuid.uuid4()
        exit_id = uuid.uuid4()
        orphan_id = uuid.uuid4()
        graph = make_graph(
            nodes=[
                (entry_id, "entry", ENTRY),
                (exit_id, "exit", EXIT),
                (orphan_id, "orphan", "llm_call"),
            ],
            edges=[(entry_id, exit_id, "unconditional")],
        )
        repo = StubGraphRepository(graph)
        validator = GraphValidator(repo)  # type: ignore[arg-type]

        result = validator.validate(graph.id)

        orphan_errors = [e for e in result.errors if e.error_type == "orphan_node"]
        assert len(orphan_errors) >= 1
        assert orphan_id in orphan_errors[0].node_ids

    def test_detects_unreachable_nodes_from_entry(self):
        """Test 1.4: Validator flags nodes unreachable from entry via BFS/DFS."""
        entry_id = uuid.uuid4()
        a_id = uuid.uuid4()
        b_id = uuid.uuid4()
        exit_id = uuid.uuid4()
        graph = make_graph(
            nodes=[
                (entry_id, "entry", ENTRY),
                (a_id, "A", "llm_call"),
                (b_id, "B", "llm_call"),
                (exit_id, "exit", EXIT),
            ],
            edges=[
                (entry_id, a_id, "unconditional"),
                (b_id, exit_id, "unconditional"),
            ],
        )
        repo = StubGraphRepository(graph)
        validator = GraphValidator(repo)  # type: ignore[arg-type]

        result = validator.validate(graph.id)

        unreachable_errors = [
            e for e in result.errors if e.error_type == "unreachable_node"
        ]
        assert len(unreachable_errors) >= 1
        unreachable_ids = []
        for err in unreachable_errors:
            unreachable_ids.extend(err.node_ids)
        assert b_id in unreachable_ids

    def test_detects_cycles(self):
        """Test 1.5: Validator detects cycle entry->A->B->A."""
        entry_id = uuid.uuid4()
        a_id = uuid.uuid4()
        b_id = uuid.uuid4()
        exit_id = uuid.uuid4()
        graph = make_graph(
            nodes=[
                (entry_id, "entry", ENTRY),
                (a_id, "A", "llm_call"),
                (b_id, "B", "llm_call"),
                (exit_id, "exit", EXIT),
            ],
            edges=[
                (entry_id, a_id, "unconditional"),
                (a_id, b_id, "unconditional"),
                (b_id, a_id, "unconditional"),
            ],
        )
        repo = StubGraphRepository(graph)
        validator = GraphValidator(repo)  # type: ignore[arg-type]

        result = validator.validate(graph.id)

        cycle_errors = [e for e in result.errors if e.error_type == "cycle_detected"]
        assert len(cycle_errors) >= 1
        cycle_ids = []
        for err in cycle_errors:
            cycle_ids.extend(err.node_ids)
        assert a_id in cycle_ids
        assert b_id in cycle_ids

    def test_returns_multiple_errors_for_multiple_problems(self):
        """Test 1.9: Validator collects all errors without short-circuiting."""
        orphan_id = uuid.uuid4()
        graph = make_graph(
            nodes=[
                (uuid.uuid4(), "no-entry", "llm_call"),
                (uuid.uuid4(), "no-exit", "llm_call"),
                (orphan_id, "orphan", "llm_call"),
            ],
            edges=[],
        )
        repo = StubGraphRepository(graph)
        validator = GraphValidator(repo)  # type: ignore[arg-type]

        result = validator.validate(graph.id)

        assert result.is_valid is False
        error_types = {e.error_type for e in result.errors}
        assert "missing_entry" in error_types
        assert "missing_exit" in error_types
        assert len(result.errors) >= 3

    def test_raises_entity_not_found_for_nonexistent_graph(self):
        """Test 1.10: Validator raises EntityNotFoundError for missing graph."""
        repo = StubGraphRepository(None)
        validator = GraphValidator(repo)  # type: ignore[arg-type]

        with pytest.raises(EntityNotFoundError):
            validator.validate(uuid.uuid4())


class TestGraphValidatorValid:
    """Tests for GraphValidator accepting valid graphs."""

    def test_accepts_valid_linear_graph(self):
        """Test 1.6: Valid linear graph entry->A->B->exit passes validation."""
        entry_id = uuid.uuid4()
        a_id = uuid.uuid4()
        b_id = uuid.uuid4()
        exit_id = uuid.uuid4()
        graph = make_graph(
            nodes=[
                (entry_id, "entry", ENTRY),
                (a_id, "A", "llm_call"),
                (b_id, "B", "llm_call"),
                (exit_id, "exit", EXIT),
            ],
            edges=[
                (entry_id, a_id, "unconditional"),
                (a_id, b_id, "unconditional"),
                (b_id, exit_id, "unconditional"),
            ],
        )
        repo = StubGraphRepository(graph)
        validator = GraphValidator(repo)  # type: ignore[arg-type]

        result = validator.validate(graph.id)

        assert result.is_valid is True
        assert result.errors == []

    def test_accepts_valid_branching_graph(self):
        """Test 1.7: Valid branching graph with multiple paths to exit."""
        entry_id = uuid.uuid4()
        a_id = uuid.uuid4()
        b_id = uuid.uuid4()
        exit_id = uuid.uuid4()
        graph = make_graph(
            nodes=[
                (entry_id, "entry", ENTRY),
                (a_id, "A", "llm_call"),
                (b_id, "B", "llm_call"),
                (exit_id, "exit", EXIT),
            ],
            edges=[
                (entry_id, a_id, "unconditional"),
                (entry_id, b_id, "unconditional"),
                (a_id, exit_id, "unconditional"),
                (b_id, exit_id, "unconditional"),
            ],
        )
        repo = StubGraphRepository(graph)
        validator = GraphValidator(repo)  # type: ignore[arg-type]

        result = validator.validate(graph.id)

        assert result.is_valid is True
        assert result.errors == []

    def test_accepts_single_node_entry_exit_graph(self):
        """Test 1.8: Single node with entry_exit type and no edges is valid."""
        node_id = uuid.uuid4()
        graph = make_graph(
            nodes=[(node_id, "single", ENTRY_EXIT)],
            edges=[],
        )
        repo = StubGraphRepository(graph)
        validator = GraphValidator(repo)  # type: ignore[arg-type]

        result = validator.validate(graph.id)

        assert result.is_valid is True
        assert result.errors == []
