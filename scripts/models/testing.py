from __future__ import annotations

import uuid
from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, String
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from scripts.models.base import Base, SoftDeleteMixin, TimestampMixin


class TestSet(Base, TimestampMixin, SoftDeleteMixin):
    """A named collection of :class:`TestCase` entities for evaluating an Agent."""

    __tablename__ = "test_sets"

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
    description: Mapped[str | None] = mapped_column(String(1000), nullable=True)

    test_cases: Mapped[list[TestCase]] = relationship(
        "TestCase", back_populates="test_set"
    )


class TestCase(Base, TimestampMixin, SoftDeleteMixin):
    """A single test scenario containing a JSONB list of conversation ``turns``."""

    __tablename__ = "test_cases"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    test_set_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("test_sets.id"),
        nullable=False,
        index=True,
    )
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    turns: Mapped[list] = mapped_column(JSONB, nullable=False, default=list)

    test_set: Mapped[TestSet] = relationship("TestSet", back_populates="test_cases")


class TestRun(Base, TimestampMixin, SoftDeleteMixin):
    """A single execution of a :class:`TestSet` against an Agent.

    Tracks ``status``, ``started_at``, and ``completed_at`` timestamps.
    Owns a one-to-many relationship with :class:`TestResult`.
    """

    __tablename__ = "test_runs"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    test_set_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("test_sets.id"),
        nullable=False,
        index=True,
    )
    agent_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("agents.id"),
        nullable=False,
        index=True,
    )
    status: Mapped[str] = mapped_column(String(50), nullable=False)
    started_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    completed_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )

    results: Mapped[list[TestResult]] = relationship(
        "TestResult", back_populates="test_run"
    )


class TestResult(Base, TimestampMixin, SoftDeleteMixin):
    """The outcome of running a single :class:`TestCase` within a :class:`TestRun`.

    Stores evaluator ``scores`` and the actual conversation ``transcript``
    as JSONB columns.
    """

    __tablename__ = "test_results"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    test_run_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("test_runs.id"),
        nullable=False,
        index=True,
    )
    test_case_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("test_cases.id"),
        nullable=False,
        index=True,
    )
    status: Mapped[str] = mapped_column(String(50), nullable=False)
    scores: Mapped[dict] = mapped_column(JSONB, nullable=False, default=dict)
    transcript: Mapped[list] = mapped_column(JSONB, nullable=False, default=list)

    test_run: Mapped[TestRun] = relationship("TestRun", back_populates="results")
