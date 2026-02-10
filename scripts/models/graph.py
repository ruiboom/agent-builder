from __future__ import annotations

import uuid
from typing import TYPE_CHECKING

from sqlalchemy import Float, ForeignKey, String
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from scripts.models.base import Base, SoftDeleteMixin, TimestampMixin

if TYPE_CHECKING:
    from scripts.models.agent import Agent


class Graph(Base, TimestampMixin, SoftDeleteMixin):
    """A LangGraph agent graph owned by an :class:`~scripts.models.agent.Agent`.

    Contains collections of :class:`Node` and :class:`Edge` entities that
    define the graph topology.
    """

    __tablename__ = "graphs"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str | None] = mapped_column(String(1000), nullable=True)
    agent_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("agents.id"),
        nullable=False,
        index=True,
    )

    agent: Mapped[Agent] = relationship("Agent", back_populates="graph")
    nodes: Mapped[list[Node]] = relationship("Node", back_populates="graph")
    edges: Mapped[list[Edge]] = relationship("Edge", back_populates="graph")


class Node(Base, TimestampMixin, SoftDeleteMixin):
    """A node within a :class:`Graph`.

    Stores a JSONB ``configuration`` dict and optional visual-editor
    position coordinates (``position_x``, ``position_y``).
    """

    __tablename__ = "nodes"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    graph_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("graphs.id"),
        nullable=False,
        index=True,
    )
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    node_type: Mapped[str] = mapped_column(String(50), nullable=False)
    configuration: Mapped[dict] = mapped_column(JSONB, nullable=False, default=dict)
    position_x: Mapped[float | None] = mapped_column(Float, nullable=True)
    position_y: Mapped[float | None] = mapped_column(Float, nullable=True)

    graph: Mapped[Graph] = relationship("Graph", back_populates="nodes")


class Edge(Base, TimestampMixin, SoftDeleteMixin):
    """A directed edge between two :class:`Node` entities within a :class:`Graph`.

    ``edge_type`` is either ``"unconditional"`` or ``"conditional"``.
    Conditional edges store a routing expression in the ``condition`` column.
    """

    __tablename__ = "edges"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    graph_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("graphs.id"),
        nullable=False,
        index=True,
    )
    source_node_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("nodes.id"),
        nullable=False,
        index=True,
    )
    target_node_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("nodes.id"),
        nullable=False,
        index=True,
    )
    edge_type: Mapped[str] = mapped_column(String(50), nullable=False)
    condition: Mapped[str | None] = mapped_column(String(1000), nullable=True)

    graph: Mapped[Graph] = relationship("Graph", back_populates="edges")
