"""Tests for PythonFunction model."""

import uuid

import pytest
from scripts.models.python_function import PythonFunction
from sqlalchemy.exc import IntegrityError


class TestPythonFunctionModel:
    """Tests for PythonFunction entity creation and constraints."""

    def test_create_python_function_with_required_fields(
        self,
        db_session,
        create_agent,
    ):
        """Create PythonFunction with all required fields."""
        agent = create_agent()
        fn = PythonFunction(
            agent_id=agent.id,
            name="transform",
            code="def run(state):\n    return state\n",
            version=1,
            is_active=True,
        )
        db_session.add(fn)
        db_session.flush()

        assert fn.id is not None
        assert isinstance(fn.id, uuid.UUID)

    def test_python_function_defaults(self, db_session, create_agent):
        """PythonFunction has correct column defaults."""
        agent = create_agent()
        fn = PythonFunction(
            agent_id=agent.id,
            name="defaults-test",
            code="def run(state):\n    return state\n",
            version=1,
        )
        db_session.add(fn)
        db_session.flush()
        db_session.expire(fn)

        assert fn.is_active is True
        assert fn.created_at is not None
        assert fn.updated_at is not None
        assert fn.deleted_at is None
        assert fn.description is None

    def test_python_function_with_description(self, db_session, create_agent):
        """PythonFunction stores optional description."""
        agent = create_agent()
        fn = PythonFunction(
            agent_id=agent.id,
            name="described",
            code="def run(state):\n    return state\n",
            description="Transforms the state",
            version=1,
            is_active=True,
        )
        db_session.add(fn)
        db_session.flush()
        db_session.expire(fn)

        assert fn.description == "Transforms the state"

    def test_python_function_requires_valid_agent_id(self, db_session):
        """PythonFunction FK to agent is enforced."""
        fn = PythonFunction(
            agent_id=uuid.uuid4(),
            name="orphan",
            code="def run(state):\n    return state\n",
            version=1,
            is_active=True,
        )
        db_session.add(fn)

        with pytest.raises(IntegrityError):
            db_session.flush()
