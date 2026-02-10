"""Graph structure validator — checks for entry/exit, orphans, reachability, cycles."""

from uuid import UUID

from scripts.core.graph.types import ValidationResult
from scripts.storage.repositories.graph import GraphRepository


class GraphValidator:
    """Validates graph structure before compilation."""

    def __init__(self, graph_repo: GraphRepository) -> None:
        self._graph_repo = graph_repo

    def validate(self, graph_id: UUID) -> ValidationResult:
        """Validate the structure of a graph."""
        raise NotImplementedError
