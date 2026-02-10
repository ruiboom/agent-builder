"""Tests for PromptRepository — list_active method."""

from scripts.storage.repositories.agent import AgentRepository
from scripts.storage.repositories.prompt import PromptRepository


class TestPromptRepositoryListActive:
    """Tests for PromptRepository.list_active method."""

    def test_list_active_prompts_for_agent(self, db_session):
        """Test 8.13: PromptRepository — list active prompts for agent."""
        agent_repo = AgentRepository(db_session)
        prompt_repo = PromptRepository(db_session)

        agent = agent_repo.create(name="prompt-agent", status="draft")

        prompt_repo.create(
            agent_id=agent.id,
            name="system",
            content="v1",
            variables=[],
            version=1,
            is_active=False,
        )
        prompt_repo.create(
            agent_id=agent.id,
            name="system",
            content="v2",
            variables=[],
            version=2,
            is_active=False,
        )
        prompt_repo.create(
            agent_id=agent.id,
            name="system",
            content="v3",
            variables=[],
            version=3,
            is_active=True,
        )

        active = prompt_repo.list_active(agent_id=agent.id, name="system")
        assert len(active) == 1
        assert active[0].version == 3
