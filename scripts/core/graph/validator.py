"""Graph structure validator — checks for entry/exit, orphans, reachability, cycles."""

from collections import defaultdict
from uuid import UUID

from scripts.core.graph.types import (
    ENTRY,
    ENTRY_EXIT,
    EXIT,
    ValidationError,
    ValidationResult,
)
from scripts.storage.exceptions import EntityNotFoundError
from scripts.storage.repositories.graph import GraphRepository


class GraphValidator:
    """Validates graph structure before compilation."""

    def __init__(self, graph_repo: GraphRepository) -> None:
        self._graph_repo = graph_repo

    def validate(self, graph_id: UUID) -> ValidationResult:
        """Validate the structure of a graph."""
        graph = self._graph_repo.get_by_id(graph_id)
        if graph is None:
            raise EntityNotFoundError(f"Graph not found: {graph_id}")

        nodes = [n for n in graph.nodes if n.deleted_at is None]  # type: ignore[attr-defined]
        edges = [e for e in graph.edges if e.deleted_at is None]  # type: ignore[attr-defined]

        node_ids = {node.id for node in nodes}
        node_types = {node.id: node.node_type for node in nodes}
        node_names = {node.id: node.name for node in nodes}

        outgoing: dict[UUID, set[UUID]] = defaultdict(set)
        incoming: dict[UUID, set[UUID]] = defaultdict(set)
        for edge in edges:
            outgoing[edge.source_node_id].add(edge.target_node_id)
            incoming[edge.target_node_id].add(edge.source_node_id)

        errors: list[ValidationError] = []
        entry_nodes = self._check_entry(node_types, errors)
        self._check_exit(node_types, errors)
        self._check_orphans(
            node_ids, node_types, node_names, outgoing, incoming, errors
        )
        self._check_reachability(entry_nodes, node_ids, node_names, outgoing, errors)
        self._check_cycles(node_ids, node_names, outgoing, errors)

        return ValidationResult(is_valid=len(errors) == 0, errors=errors)

    @staticmethod
    def _check_entry(
        node_types: dict[UUID, str],
        errors: list[ValidationError],
    ) -> list[UUID]:
        """Check that at least one entry node exists. Returns entry node IDs."""
        entry_nodes = [
            nid for nid, ntype in node_types.items() if ntype in (ENTRY, ENTRY_EXIT)
        ]
        if not entry_nodes:
            errors.append(
                ValidationError(
                    error_type="missing_entry",
                    message="Graph has no entry node. Add a node with type 'entry' or 'entry_exit'.",
                )
            )
        return entry_nodes

    @staticmethod
    def _check_exit(
        node_types: dict[UUID, str],
        errors: list[ValidationError],
    ) -> None:
        """Check that at least one exit node exists."""
        exit_nodes = [
            nid for nid, ntype in node_types.items() if ntype in (EXIT, ENTRY_EXIT)
        ]
        if not exit_nodes:
            errors.append(
                ValidationError(
                    error_type="missing_exit",
                    message="Graph has no exit node. Add a node with type 'exit' or 'entry_exit'.",
                )
            )

    @staticmethod
    def _check_orphans(
        node_ids: set[UUID],
        node_types: dict[UUID, str],
        node_names: dict[UUID, str],
        outgoing: dict[UUID, set[UUID]],
        incoming: dict[UUID, set[UUID]],
        errors: list[ValidationError],
    ) -> None:
        """Check for orphan nodes with no incoming or outgoing edges."""
        for nid in node_ids:
            if node_types[nid] == ENTRY_EXIT:
                continue
            has_outgoing = len(outgoing.get(nid, set())) > 0
            has_incoming = len(incoming.get(nid, set())) > 0
            if not has_outgoing and not has_incoming:
                name = node_names.get(nid, str(nid))
                errors.append(
                    ValidationError(
                        error_type="orphan_node",
                        message=f"'{name}' has no connections. Connect it to other nodes.",
                        node_ids=[nid],
                    )
                )

    @staticmethod
    def _check_reachability(
        entry_nodes: list[UUID],
        node_ids: set[UUID],
        node_names: dict[UUID, str],
        outgoing: dict[UUID, set[UUID]],
        errors: list[ValidationError],
    ) -> None:
        """Check that all nodes are reachable from entry via BFS."""
        if not entry_nodes:
            return
        reachable: set[UUID] = set()
        queue = list(entry_nodes)
        while queue:
            current = queue.pop(0)
            if current in reachable:
                continue
            reachable.add(current)
            for target in outgoing.get(current, set()):
                if target not in reachable:
                    queue.append(target)
        unreachable = node_ids - reachable
        if unreachable:
            names = [f"'{node_names.get(nid, str(nid))}'" for nid in unreachable]
            errors.append(
                ValidationError(
                    error_type="unreachable_node",
                    message=f"Unreachable from entry: {', '.join(names)}. Add edges from an upstream node.",
                    node_ids=list(unreachable),
                )
            )

    @staticmethod
    def _check_cycles(
        node_ids: set[UUID],
        node_names: dict[UUID, str],
        outgoing: dict[UUID, set[UUID]],
        errors: list[ValidationError],
    ) -> None:
        """Detect cycles via DFS."""
        if not node_ids:
            return
        visited: set[UUID] = set()
        in_stack: set[UUID] = set()
        cycle_nodes: set[UUID] = set()

        def _dfs(node: UUID) -> None:
            visited.add(node)
            in_stack.add(node)
            for neighbour in outgoing.get(node, set()):
                if neighbour in in_stack:
                    cycle_nodes.add(neighbour)
                    cycle_nodes.add(node)
                elif neighbour not in visited:
                    _dfs(neighbour)
            in_stack.discard(node)

        for nid in node_ids:
            if nid not in visited:
                _dfs(nid)

        if cycle_nodes:
            names = [f"'{node_names.get(nid, str(nid))}'" for nid in cycle_nodes]
            errors.append(
                ValidationError(
                    error_type="cycle_detected",
                    message=f"Cycle detected involving: {', '.join(names)}. Remove an edge to break the loop.",
                    node_ids=list(cycle_nodes),
                )
            )
