"""Tests for GraphRepository — soft-delete cascade behaviour."""

from scripts.storage.repositories.agent import AgentRepository
from scripts.storage.repositories.graph import GraphRepository


class TestGraphRepositoryCascade:
    """Tests for soft-delete cascade between Agent and Graph."""

    def test_soft_deleting_agent_does_not_cascade_to_graph(self, db_session):
        """Test 8.12: Soft-deleting Agent does not cascade to Graph."""
        agent_repo = AgentRepository(db_session)
        graph_repo = GraphRepository(db_session)

        agent = agent_repo.create(name="cascade-test", status="draft")
        graph = graph_repo.create(name="linked-graph", agent_id=agent.id)

        agent_repo.soft_delete(agent.id)

        found_graph = graph_repo.get_by_id(graph.id)
        assert found_graph is not None
