from scripts.models.testing import TestSet
from scripts.storage.repositories.base import BaseRepository


class TestingRepository(BaseRepository):
    """Repository for TestSet, TestCase, TestRun, and TestResult CRUD operations."""

    model = TestSet
