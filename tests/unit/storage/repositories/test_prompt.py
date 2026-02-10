"""Tests for PromptRepository — list_active and list_versions methods."""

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


class TestPromptRepositoryListVersions:
    """Tests for PromptRepository.list_versions method."""

    def test_list_versions_returns_all_ordered_by_version(self, db_session):
        """Test 9.1: list_versions returns all versions (active + inactive) ordered by version."""
        agent_repo = AgentRepository(db_session)
        prompt_repo = PromptRepository(db_session)

        agent = agent_repo.create(name="versions-agent", status="draft")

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

        versions = prompt_repo.list_versions(agent_id=agent.id, name="system")

        assert len(versions) == 3
        assert versions[0].version == 1
        assert versions[1].version == 2
        assert versions[2].version == 3
        # Includes both active and inactive
        active_flags = [v.is_active for v in versions]
        assert False in active_flags
        assert True in active_flags
