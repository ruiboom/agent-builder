"""Tests for TimestampMixin and SoftDeleteMixin behaviour."""

import time
from datetime import UTC, datetime


class TestTimestampMixin:
    """Tests for TimestampMixin column behaviour."""

    def test_created_at_set_on_insert(self, db_session, create_agent):
        """Test 1.1: TimestampMixin sets created_at on insert."""
        agent = create_agent(name="ts-created")
        db_session.expire(agent)

        assert agent.created_at is not None
        assert isinstance(agent.created_at, datetime)

    def test_updated_at_set_on_insert(self, db_session, create_agent):
        """Test 1.2: TimestampMixin sets updated_at on insert."""
        agent = create_agent(name="ts-updated")
        db_session.expire(agent)

        assert agent.updated_at is not None
        assert isinstance(agent.updated_at, datetime)

    def test_updated_at_changes_on_modification(self, db_session, create_agent):
        """Test 1.3: TimestampMixin updates updated_at on modification."""
        agent = create_agent(name="ts-modify")
        db_session.expire(agent)
        original_created_at = agent.created_at
        original_updated_at = agent.updated_at

        time.sleep(0.05)
        agent.status = "active"
        db_session.flush()
        db_session.expire(agent)

        assert agent.created_at == original_created_at
        assert agent.updated_at != original_updated_at


class TestSoftDeleteMixin:
    """Tests for SoftDeleteMixin column behaviour."""

    def test_deleted_at_defaults_to_none(self, db_session, create_agent):
        """Test 1.4: SoftDeleteMixin defaults deleted_at to None."""
        agent = create_agent(name="sd-default")

        assert agent.deleted_at is None

    def test_deleted_at_set_on_soft_delete(self, db_session, create_agent):
        """Test 1.5: SoftDeleteMixin sets deleted_at on soft delete."""
        agent = create_agent(name="sd-delete")
        agent.deleted_at = datetime.now(UTC)
        db_session.flush()
        db_session.expire(agent)

        assert agent.deleted_at is not None
        assert isinstance(agent.deleted_at, datetime)
