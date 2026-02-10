"""Tests for Agent model."""

import uuid

import pytest
from scripts.models.agent import Agent
from scripts.models.graph import Graph
from sqlalchemy.exc import IntegrityError


class TestAgentModel:
    """Tests for Agent entity creation, constraints, and relationships."""

    def test_create_agent_with_required_fields(self, db_session, create_agent):
        """Test 2.1: Create Agent with required fields."""
        agent = create_agent(name="test-agent", status="draft")

        assert agent.id is not None
        assert isinstance(agent.id, uuid.UUID)
        assert agent.name == "test-agent"
        assert agent.status == "draft"

    def test_agent_name_unique_constraint(self, db_session, create_agent):
        """Test 2.2: Agent name unique constraint."""
        create_agent(name="duplicate")

        with pytest.raises(IntegrityError):
            agent2 = Agent(name="duplicate", status="draft")
            db_session.add(agent2)
            db_session.flush()

    def test_agent_optional_fields_default_to_none(self, db_session, create_agent):
        """Test 2.3: Agent optional fields default to None."""
        agent = create_agent(name="no-optionals")

        assert agent.description is None

    def test_agent_graph_one_to_one_relationship(self, db_session, create_agent):
        """Test 2.4: Agent-Graph one-to-one relationship."""
        agent = create_agent(name="with-graph")
        graph = Graph(name="flow", agent_id=agent.id)
        db_session.add(graph)
        db_session.flush()
        db_session.expire_all()

        assert agent.graph is not None
        assert agent.graph.id == graph.id
        assert graph.agent.id == agent.id
