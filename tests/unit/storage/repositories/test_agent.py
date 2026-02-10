"""Tests for AgentRepository CRUD operations."""

import uuid

import pytest
from scripts.storage.exceptions import DuplicateEntityError
from scripts.storage.repositories.agent import AgentRepository


class TestAgentRepositoryCreate:
    """Tests for AgentRepository.create."""

    def test_create_persists_entity_and_returns_it(self, db_session):
        """Test 8.1: create persists entity and returns it."""
        repo = AgentRepository(db_session)
        agent = repo.create(name="agent-1", status="draft")

        assert agent.id is not None
        assert isinstance(agent.id, uuid.UUID)
        assert agent.name == "agent-1"

    def test_create_raises_error_for_duplicate_name(self, db_session):
        """Test 8.11: create raises error for duplicate agent name."""
        repo = AgentRepository(db_session)
        repo.create(name="unique", status="draft")

        with pytest.raises(DuplicateEntityError):
            repo.create(name="unique", status="draft")


class TestAgentRepositoryGetById:
    """Tests for AgentRepository.get_by_id."""

    def test_get_by_id_returns_the_entity(self, db_session):
        """Test 8.2: get_by_id returns the entity."""
        repo = AgentRepository(db_session)
        agent = repo.create(name="findme", status="draft")
        found = repo.get_by_id(agent.id)

        assert found is not None
        assert found.id == agent.id

    def test_get_by_id_returns_none_for_nonexistent(self, db_session):
        """Test 8.3: get_by_id returns None for non-existent ID."""
        repo = AgentRepository(db_session)
        found = repo.get_by_id(uuid.uuid4())

        assert found is None

    def test_get_by_id_excludes_soft_deleted_by_default(self, db_session):
        """Test 8.4: get_by_id excludes soft-deleted records by default."""
        repo = AgentRepository(db_session)
        agent = repo.create(name="todelete", status="draft")
        repo.soft_delete(agent.id)

        found = repo.get_by_id(agent.id)
        assert found is None

    def test_get_by_id_includes_soft_deleted_with_flag(self, db_session):
        """Test 8.5: get_by_id includes soft-deleted with include_deleted."""
        repo = AgentRepository(db_session)
        agent = repo.create(name="deleted-but-findable", status="draft")
        repo.soft_delete(agent.id)

        found = repo.get_by_id(agent.id, include_deleted=True)
        assert found is not None
        assert found.deleted_at is not None


class TestAgentRepositoryList:
    """Tests for AgentRepository.list."""

    def test_list_returns_all_active_entities(self, db_session):
        """Test 8.6: list returns all active entities."""
        repo = AgentRepository(db_session)
        repo.create(name="a1", status="draft")
        repo.create(name="a2", status="draft")
        agent3 = repo.create(name="a3", status="draft")
        repo.soft_delete(agent3.id)

        results = repo.list()
        assert len(results) == 2

    def test_list_supports_limit_and_offset(self, db_session):
        """Test 8.7: list supports limit and offset."""
        repo = AgentRepository(db_session)
        for i in range(5):
            repo.create(name=f"agent-{i}", status="draft")

        results = repo.list(limit=2, offset=1)
        assert len(results) == 2


class TestAgentRepositoryUpdate:
    """Tests for AgentRepository.update."""

    def test_update_modifies_entity_fields(self, db_session):
        """Test 8.8: update modifies entity fields."""
        repo = AgentRepository(db_session)
        agent = repo.create(name="original", status="draft")

        updated = repo.update(agent.id, name="renamed")

        assert updated.name == "renamed"


class TestAgentRepositorySoftDelete:
    """Tests for AgentRepository.soft_delete."""

    def test_soft_delete_sets_deleted_at(self, db_session):
        """Test 8.9: soft_delete sets deleted_at."""
        repo = AgentRepository(db_session)
        agent = repo.create(name="to-delete", status="draft")
        repo.soft_delete(agent.id)

        assert agent.deleted_at is not None

    def test_soft_delete_is_idempotent(self, db_session):
        """Test 8.10: soft_delete on already-deleted entity is idempotent."""
        repo = AgentRepository(db_session)
        agent = repo.create(name="delete-twice", status="draft")
        repo.soft_delete(agent.id)
        first_deleted_at = agent.deleted_at

        repo.soft_delete(agent.id)
        assert agent.deleted_at == first_deleted_at
