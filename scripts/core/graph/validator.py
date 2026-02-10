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

        errors: list[ValidationError] = []
        nodes = graph.nodes  # type: ignore[attr-defined]
        edges = graph.edges  # type: ignore[attr-defined]

        node_ids = {node.id for node in nodes}
        node_types = {node.id: node.node_type for node in nodes}

        # Check entry node
        entry_nodes = [
            nid for nid, ntype in node_types.items() if ntype in (ENTRY, ENTRY_EXIT)
        ]
        has_entry = len(entry_nodes) > 0
        if not has_entry:
            errors.append(
                ValidationError(
                    error_type="missing_entry",
                    message="Graph has no entry node",
                )
            )

        # Check exit node
        exit_nodes = [
            nid for nid, ntype in node_types.items() if ntype in (EXIT, ENTRY_EXIT)
        ]
        has_exit = len(exit_nodes) > 0
        if not has_exit:
            errors.append(
                ValidationError(
                    error_type="missing_exit",
                    message="Graph has no exit node",
                )
            )

        # Build adjacency map
        outgoing: dict[UUID, set[UUID]] = defaultdict(set)
        incoming: dict[UUID, set[UUID]] = defaultdict(set)
        for edge in edges:
            outgoing[edge.source_node_id].add(edge.target_node_id)
            incoming[edge.target_node_id].add(edge.source_node_id)

        # Check orphan nodes (no incoming and no outgoing edges)
        # Entry nodes are exempt from needing incoming edges
        # Exit nodes are exempt from needing outgoing edges
        # entry_exit nodes with no edges are valid (single-node graph)
        for nid in node_ids:
            ntype = node_types[nid]
            has_outgoing = len(outgoing.get(nid, set())) > 0
            has_incoming = len(incoming.get(nid, set())) > 0

            if ntype == ENTRY_EXIT:
                continue

            if not has_outgoing and not has_incoming:
                errors.append(
                    ValidationError(
                        error_type="orphan_node",
                        message=f"Node {nid} has no incoming or outgoing edges",
                        node_ids=[nid],
                    )
                )

        # Check reachability from entry (only if entry exists)
        if has_entry:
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
                errors.append(
                    ValidationError(
                        error_type="unreachable_node",
                        message="Nodes unreachable from entry",
                        node_ids=list(unreachable),
                    )
                )

        # Check for cycles (DFS-based)
        if node_ids:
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
                errors.append(
                    ValidationError(
                        error_type="cycle_detected",
                        message="Graph contains a cycle",
                        node_ids=list(cycle_nodes),
                    )
                )

        is_valid = len(errors) == 0
        return ValidationResult(is_valid=is_valid, errors=errors)
