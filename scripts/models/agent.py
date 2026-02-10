from __future__ import annotations

import uuid
from typing import TYPE_CHECKING

from sqlalchemy import String
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from scripts.models.base import Base, SoftDeleteMixin, TimestampMixin

if TYPE_CHECKING:
    from scripts.models.graph import Graph


class Agent(Base, TimestampMixin, SoftDeleteMixin):
    """An AI agent — the top-level entity that owns graphs, prompts,
    knowledge bases, and test sets.

    Has a unique name and an optional one-to-one relationship with
    :class:`~scripts.models.graph.Graph`.
    """

    __tablename__ = "agents"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    name: Mapped[str] = mapped_column(String(255), nullable=False, unique=True)
    description: Mapped[str | None] = mapped_column(String(1000), nullable=True)
    status: Mapped[str] = mapped_column(String(50), nullable=False)

    graph: Mapped[Graph | None] = relationship(
        "Graph", back_populates="agent", uselist=False
    )
