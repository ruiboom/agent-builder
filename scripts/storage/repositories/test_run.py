"""Repository for TestRun CRUD operations with custom query methods."""

import uuid
from typing import Any

from sqlalchemy import select

from scripts.models.testing import TestRun
from scripts.storage.repositories.base import BaseRepository


class TestRunRepository(BaseRepository):
    """Repository for TestRun entities with status and filtering queries."""

    model = TestRun

    def list_by_agent_id(self, agent_id: uuid.UUID) -> list[Any]:
        """List TestRuns filtered by agent_id, ordered by created_at desc."""
        stmt = (
            select(TestRun)
            .where(TestRun.agent_id == agent_id)
            .where(TestRun.deleted_at.is_(None))
            .order_by(TestRun.created_at.desc())
        )
        return list(self.session.execute(stmt).scalars().all())

    def list_by_test_set_id(self, test_set_id: uuid.UUID) -> list[Any]:
        """List TestRuns filtered by test_set_id, ordered by created_at desc."""
        stmt = (
            select(TestRun)
            .where(TestRun.test_set_id == test_set_id)
            .where(TestRun.deleted_at.is_(None))
            .order_by(TestRun.created_at.desc())
        )
        return list(self.session.execute(stmt).scalars().all())
