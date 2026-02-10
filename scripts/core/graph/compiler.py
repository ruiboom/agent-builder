"""Graph compiler — translates validated graphs to LangGraph StateGraph definitions."""

from typing import Any
from uuid import UUID

from scripts.core.graph.validator import GraphValidator
from scripts.storage.repositories.graph import GraphRepository


class GraphCompiler:
    """Compiles a validated graph into a LangGraph StateGraph."""

    def __init__(
        self, validator: GraphValidator, graph_repo: GraphRepository
    ) -> None:
        self._validator = validator
        self._graph_repo = graph_repo

    def compile(self, graph_id: UUID) -> Any:
        """Compile a validated graph to a LangGraph StateGraph."""
        raise NotImplementedError
