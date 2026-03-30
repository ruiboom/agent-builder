from __future__ import annotations

import uuid

from sqlalchemy import Boolean, ForeignKey, Index, Integer, String, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column

from scripts.models.base import Base, SoftDeleteMixin, TimestampMixin


class PythonFunction(Base, TimestampMixin, SoftDeleteMixin):
    """A versioned Python function belonging to an Agent.

    Stores executable Python source code that defines a ``run(state)``
    function. Supports version tracking with an ``is_active`` flag.
    A composite index on ``(agent_id, name, version)`` supports
    active-version lookups.
    """

    __tablename__ = "python_functions"
    __table_args__ = (
        Index(
            "ix_python_functions_agent_name_version",
            "agent_id",
            "name",
            "version",
        ),
    )

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    agent_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("agents.id"),
        nullable=False,
        index=True,
    )
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    code: Mapped[str] = mapped_column(Text, nullable=False)
    description: Mapped[str | None] = mapped_column(String(1000), nullable=True)
    version: Mapped[int] = mapped_column(Integer, nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
