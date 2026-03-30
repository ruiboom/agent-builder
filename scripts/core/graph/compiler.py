"""Graph compiler — translates validated graphs to LangGraph StateGraph definitions."""

from collections import defaultdict
from collections.abc import Callable
from typing import Any
from uuid import UUID

from langgraph.graph import END, START, StateGraph  # type: ignore[import-untyped]

from scripts.core.agent.types import AgentState
from scripts.core.graph.types import ENTRY, ENTRY_EXIT, EXIT, GraphNotValidatedError
from scripts.core.graph.validator import GraphValidator
from scripts.storage.repositories.graph import GraphRepository

# Type alias: given a node ORM object, return a callable for the graph.
NodeFnBuilder = Callable[[Any], Any]


def _make_placeholder(name: str) -> Any:
    """Create a placeholder node function that passes state through."""

    def _placeholder(state: Any) -> Any:
        return state

    _placeholder.__name__ = name
    return _placeholder


class GraphCompiler:
    """Compiles a validated graph into a LangGraph StateGraph."""

    def __init__(self, validator: GraphValidator, graph_repo: GraphRepository) -> None:
        self._validator = validator
        self._graph_repo = graph_repo

    def compile(
        self,
        graph_id: UUID,
        node_fn_builder: NodeFnBuilder | None = None,
    ) -> StateGraph:
        """Compile a validated graph to a LangGraph StateGraph.

        Args:
            graph_id: UUID of the graph to compile.
            node_fn_builder: Optional callable that receives a node ORM
                object and returns the function to execute for that node.
                When *None*, a pass-through placeholder is used.
        """
        result = self._validator.validate(graph_id)
        if not result.is_valid:
            raise GraphNotValidatedError(
                f"Graph {graph_id} failed validation: "
                + ", ".join(e.message for e in result.errors)
            )

        graph = self._graph_repo.get_by_id(graph_id)
        assert graph is not None  # validated above
        nodes = graph.nodes  # type: ignore[attr-defined]
        edges = graph.edges  # type: ignore[attr-defined]

        node_map = {node.id: node for node in nodes}
        sg = StateGraph(AgentState)  # type: ignore[type-var]

        # Add non-entry, non-exit nodes
        for node in nodes:
            if node.node_type in (ENTRY, EXIT, ENTRY_EXIT):
                continue
            fn = (
                node_fn_builder(node)
                if node_fn_builder
                else _make_placeholder(node.name)
            )
            sg.add_node(node.name, fn)

        # Group edges by source for conditional detection
        edges_by_source: dict[UUID, list[Any]] = defaultdict(list)
        for edge in edges:
            edges_by_source[edge.source_node_id].append(edge)

        # Wire edges
        for source_id, source_edges in edges_by_source.items():
            source_node = node_map[source_id]
            source_name = self._resolve_name(source_node)

            conditional = [e for e in source_edges if e.edge_type == "conditional"]
            unconditional = [e for e in source_edges if e.edge_type != "conditional"]

            # Add unconditional edges
            for edge in unconditional:
                target_node = node_map[edge.target_node_id]
                target_name = self._resolve_name(target_node)
                sg.add_edge(source_name, target_name)

            # Add conditional edges
            if conditional:
                condition_map = {}
                for edge in conditional:
                    target_node = node_map[edge.target_node_id]
                    target_name = self._resolve_name(target_node)
                    condition_map[edge.condition] = target_name

                def _router(state: Any, _map: dict[str, str] = condition_map) -> str:
                    return list(_map.values())[0]

                sg.add_conditional_edges(source_name, _router, condition_map)

        # Set entry and finish points
        for node in nodes:
            if node.node_type in (ENTRY, ENTRY_EXIT):
                # Find outgoing edges from entry to set START -> first node
                entry_edges = edges_by_source.get(node.id, [])
                if entry_edges:
                    for edge in entry_edges:
                        target = node_map[edge.target_node_id]
                        sg.add_edge(START, target.name)
                elif node.node_type == ENTRY_EXIT:
                    # Single entry_exit node — wire START to END
                    sg.add_node(node.name, _make_placeholder(node.name))
                    sg.add_edge(START, node.name)
                    sg.add_edge(node.name, END)

        # Wire exit nodes to END
        for node in nodes:
            if node.node_type == EXIT:
                # Find edges pointing TO exit and wire them to END instead
                for edge in edges:
                    if edge.target_node_id == node.id:
                        source_node = node_map[edge.source_node_id]
                        sg.add_edge(source_node.name, END)

        return sg

    @staticmethod
    def _resolve_name(node: Any) -> str:
        """Resolve a node to its StateGraph name."""
        if node.node_type in (ENTRY, ENTRY_EXIT):
            return START
        if node.node_type == EXIT:
            return END
        return node.name  # type: ignore[no-any-return]
