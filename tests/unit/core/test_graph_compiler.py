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
from scripts.storage.exceptions import EntityNotFoundError

from tests.unit.core.stubs import StubGraphRepository, StubValidator, make_graph


class TestGraphCompiler:
    """Tests for GraphCompiler.compile method."""

    def test_compiles_valid_linear_graph_to_state_graph(self):
        """Test 2.1: Compiler produces a StateGraph from a valid linear graph."""
        entry_id = uuid.uuid4()
        a_id = uuid.uuid4()
        exit_id = uuid.uuid4()
        graph = make_graph(
            nodes=[
                (entry_id, "entry", ENTRY),
                (a_id, "A", "llm_call"),
                (exit_id, "exit", EXIT),
            ],
            edges=[
                (entry_id, a_id, "unconditional", None),
                (a_id, exit_id, "unconditional", None),
            ],
        )
        validator = StubValidator(result=ValidationResult(is_valid=True, errors=[]))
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

        graph = make_graph(
            nodes=[
                (entry_id, "entry", ENTRY),
                (a_id, "A", "llm_call"),
                (b_id, "B", "llm_call"),
                (c_id, "C", "llm_call"),
                (exit_id, "exit", EXIT),
            ],
            edges=[
                (entry_id, a_id, "unconditional", None),
                (a_id, b_id, "conditional", "true"),
                (a_id, c_id, "conditional", "false"),
                (b_id, exit_id, "unconditional", None),
                (c_id, exit_id, "unconditional", None),
            ],
        )

        validator = StubValidator(result=ValidationResult(is_valid=True, errors=[]))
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
        validator = StubValidator(raise_error=EntityNotFoundError("Graph not found"))
        repo = StubGraphRepository(None)
        compiler = GraphCompiler(validator, repo)  # type: ignore[arg-type]

        with pytest.raises(EntityNotFoundError):
            compiler.compile(uuid.uuid4())
