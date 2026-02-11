"""Repository for TestCase CRUD operations."""

from scripts.models.testing import TestCase
from scripts.storage.repositories.base import BaseRepository


class TestCaseRepository(BaseRepository):
    """Repository for TestCase entities."""

    model = TestCase
