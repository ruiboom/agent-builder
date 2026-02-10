"""Tests for Prompt model."""

import uuid

import pytest
from scripts.models.prompt import Prompt
from sqlalchemy.exc import IntegrityError


class TestPromptModel:
    """Tests for Prompt entity creation and constraints."""

    def test_create_prompt_with_required_fields(self, db_session, create_agent):
        """Test 4.1: Create Prompt with required fields."""
        agent = create_agent()
        prompt = Prompt(
            agent_id=agent.id,
            name="system",
            content="You are...",
            variables=[],
            version=1,
            is_active=True,
        )
        db_session.add(prompt)
        db_session.flush()

        assert prompt.id is not None
        assert isinstance(prompt.id, uuid.UUID)

    def test_prompt_variables_stores_list_of_strings(self, db_session, create_agent):
        """Test 4.2: Prompt variables stores list of strings."""
        agent = create_agent()
        prompt = Prompt(
            agent_id=agent.id,
            name="greeting",
            content="Hello {name} in {context}",
            variables=["name", "context"],
            version=1,
            is_active=True,
        )
        db_session.add(prompt)
        db_session.flush()
        db_session.expire(prompt)

        assert prompt.variables == ["name", "context"]

    def test_prompt_requires_valid_agent_id(self, db_session):
        """Test 4.3: Prompt requires valid agent_id."""
        prompt = Prompt(
            agent_id=uuid.uuid4(),
            name="orphan",
            content="text",
            variables=[],
            version=1,
            is_active=True,
        )
        db_session.add(prompt)

        with pytest.raises(IntegrityError):
            db_session.flush()

    def test_prompt_with_empty_variables_list(self, db_session, create_agent):
        """Test 4.4: Prompt with empty variables list."""
        agent = create_agent()
        prompt = Prompt(
            agent_id=agent.id,
            name="static",
            content="Fixed content",
            variables=[],
            version=1,
            is_active=True,
        )
        db_session.add(prompt)
        db_session.flush()
        db_session.expire(prompt)

        assert prompt.variables == []
