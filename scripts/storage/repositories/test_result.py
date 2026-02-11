"""Repository for TestResult CRUD operations with custom query methods."""

import uuid
from typing import Any

from sqlalchemy import select

from scripts.models.testing import TestResult
from scripts.storage.repositories.base import BaseRepository


class TestResultRepository(BaseRepository):
    """Repository for TestResult entities with bulk create and filtering."""

    model = TestResult

    def list_by_run_id(self, test_run_id: uuid.UUID) -> list[Any]:
        """List TestResults filtered by test_run_id."""
        stmt = (
            select(TestResult)
            .where(TestResult.test_run_id == test_run_id)
            .where(TestResult.deleted_at.is_(None))
        )
        return list(self.session.execute(stmt).scalars().all())

    def bulk_create(self, results: list[dict[str, Any]]) -> list[TestResult]:
        """Bulk create TestResult records."""
        entities = [TestResult(**data) for data in results]
        self.session.add_all(entities)
        self.session.flush()
        return entities
