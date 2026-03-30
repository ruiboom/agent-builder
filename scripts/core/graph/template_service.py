"""Service for applying graph templates to agents."""

from __future__ import annotations

import logging
import uuid
from datetime import UTC, datetime

from sqlalchemy import select
from sqlalchemy.orm import Session

from scripts.core.graph.templates import get_template
from scripts.models.graph import Edge, Node
from scripts.storage.exceptions import EntityNotFoundError

logger = logging.getLogger(__name__)


class TemplateNotFoundError(Exception):
    """Raised when a template ID does not match any registered template."""


class TemplateService:
    """Applies graph templates by creating nodes and edges from blueprints."""

    def __init__(self, session: Session) -> None:
        self.session = session

    def apply_template(self, graph_id: uuid.UUID, template_id: str) -> dict[str, int]:
        """Replace a graph's nodes and edges with those from a template.

        Returns a dict with ``node_count`` and ``edge_count``.
        """
        template = get_template(template_id)
        if template is None:
            raise TemplateNotFoundError(f"Template '{template_id}' not found")

        # Verify graph exists
        from scripts.models.graph import Graph

        graph = self.session.execute(
            select(Graph).where(Graph.id == graph_id).where(Graph.deleted_at.is_(None))
        ).scalar_one_or_none()
        if graph is None:
            raise EntityNotFoundError(f"Graph {graph_id} not found")

        # Soft-delete existing edges first (FK references nodes)
        self._soft_delete_edges(graph_id)
        # Soft-delete existing nodes
        self._soft_delete_nodes(graph_id)

        # Create nodes from blueprint, tracking name → id for edge wiring
        name_to_id: dict[str, uuid.UUID] = {}
        for bp in template.node_blueprints:
            node = Node(
                graph_id=graph_id,
                name=bp.name,
                node_type=bp.node_type,
                configuration=dict(bp.configuration),
                position_x=bp.position_x,
                position_y=bp.position_y,
            )
            self.session.add(node)
            self.session.flush()
            name_to_id[bp.name] = node.id

        # Create edges from blueprint
        for edge_bp in template.edge_blueprints:
            source_id = name_to_id[edge_bp.source_node_name]
            target_id = name_to_id[edge_bp.target_node_name]
            edge = Edge(
                graph_id=graph_id,
                source_node_id=source_id,
                target_node_id=target_id,
                edge_type=edge_bp.edge_type,
                condition=edge_bp.condition,
            )
            self.session.add(edge)

        self.session.flush()

        logger.info(
            "Applied template '%s' to graph %s: %d nodes, %d edges",
            template_id,
            graph_id,
            len(template.node_blueprints),
            len(template.edge_blueprints),
        )

        return {
            "node_count": len(template.node_blueprints),
            "edge_count": len(template.edge_blueprints),
        }

    def _soft_delete_nodes(self, graph_id: uuid.UUID) -> None:
        """Soft-delete all active nodes for a graph."""
        now = datetime.now(UTC)
        nodes = (
            self.session.execute(
                select(Node)
                .where(Node.graph_id == graph_id)
                .where(Node.deleted_at.is_(None))
            )
            .scalars()
            .all()
        )
        for node in nodes:
            node.deleted_at = now  # type: ignore[assignment]
        if nodes:
            self.session.flush()

    def _soft_delete_edges(self, graph_id: uuid.UUID) -> None:
        """Soft-delete all active edges for a graph."""
        now = datetime.now(UTC)
        edges = (
            self.session.execute(
                select(Edge)
                .where(Edge.graph_id == graph_id)
                .where(Edge.deleted_at.is_(None))
            )
            .scalars()
            .all()
        )
        for edge in edges:
            edge.deleted_at = now  # type: ignore[assignment]
        if edges:
            self.session.flush()
