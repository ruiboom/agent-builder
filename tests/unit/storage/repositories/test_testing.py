"""Tests for TestingRepository CRUD operations."""

import uuid

from scripts.storage.repositories.agent import AgentRepository
from scripts.storage.repositories.testing import TestingRepository


class TestTestingRepositoryCrud:
    """Tests for TestingRepository base CRUD."""

    def test_create_and_get_by_id(self, db_session):
        """Test 8.15: TestingRepository — CRUD operations."""
        agent_repo = AgentRepository(db_session)
        testing_repo = TestingRepository(db_session)

        agent = agent_repo.create(name="testing-agent", status="draft")
        test_set = testing_repo.create(agent_id=agent.id, name="regression")

        assert test_set.id is not None
        assert isinstance(test_set.id, uuid.UUID)

        found = testing_repo.get_by_id(test_set.id)
        assert found is not None
        assert found.id == test_set.id
