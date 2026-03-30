"""Tests for PythonFunctionRepository — list_active, list_by_agent_id, list_versions."""

from datetime import UTC, datetime

from scripts.storage.repositories.agent import AgentRepository
from scripts.storage.repositories.python_function import PythonFunctionRepository


class TestPythonFunctionRepositoryListActive:
    """Tests for PythonFunctionRepository.list_active method."""

    def test_list_active_returns_only_active_functions(self, db_session):
        """list_active returns only active, non-deleted functions for agent+name."""
        agent_repo = AgentRepository(db_session)
        fn_repo = PythonFunctionRepository(db_session)

        agent = agent_repo.create(name="fn-agent", status="draft")

        fn_repo.create(
            agent_id=agent.id,
            name="transform",
            code="def run(state):\n    return state\n",
            version=1,
            is_active=False,
        )
        fn_repo.create(
            agent_id=agent.id,
            name="transform",
            code="def run(state):\n    return state\n",
            version=2,
            is_active=False,
        )
        fn_repo.create(
            agent_id=agent.id,
            name="transform",
            code="def run(state):\n    return state\n",
            version=3,
            is_active=True,
        )

        active = fn_repo.list_active(agent_id=agent.id, name="transform")
        assert len(active) == 1
        assert active[0].version == 3

    def test_list_active_excludes_soft_deleted(self, db_session):
        """list_active excludes soft-deleted records."""
        agent_repo = AgentRepository(db_session)
        fn_repo = PythonFunctionRepository(db_session)

        agent = agent_repo.create(name="deleted-agent", status="draft")

        fn = fn_repo.create(
            agent_id=agent.id,
            name="transform",
            code="def run(state):\n    return state\n",
            version=1,
            is_active=True,
        )
        fn.deleted_at = datetime.now(UTC)
        db_session.flush()

        active = fn_repo.list_active(agent_id=agent.id, name="transform")
        assert len(active) == 0


class TestPythonFunctionRepositoryListByAgentId:
    """Tests for PythonFunctionRepository.list_by_agent_id method."""

    def test_list_by_agent_id_returns_all_ordered(self, db_session):
        """list_by_agent_id returns all non-deleted functions."""
        agent_repo = AgentRepository(db_session)
        fn_repo = PythonFunctionRepository(db_session)

        agent = agent_repo.create(name="list-agent", status="draft")

        fn_repo.create(
            agent_id=agent.id,
            name="beta",
            code="def run(state):\n    return state\n",
            version=1,
            is_active=True,
        )
        fn_repo.create(
            agent_id=agent.id,
            name="alpha",
            code="def run(state):\n    return state\n",
            version=1,
            is_active=True,
        )
        fn_repo.create(
            agent_id=agent.id,
            name="alpha",
            code="def run(state):\n    return state\n",
            version=2,
            is_active=False,
        )

        fns = fn_repo.list_by_agent_id(agent_id=agent.id)
        assert len(fns) == 3
        assert fns[0].name == "alpha"
        assert fns[0].version == 1
        assert fns[1].name == "alpha"
        assert fns[1].version == 2
        assert fns[2].name == "beta"


class TestPythonFunctionRepositoryListVersions:
    """Tests for PythonFunctionRepository.list_versions method."""

    def test_list_versions_returns_all_ordered_by_version(self, db_session):
        """list_versions returns all versions for agent+name ordered by version."""
        agent_repo = AgentRepository(db_session)
        fn_repo = PythonFunctionRepository(db_session)

        agent = agent_repo.create(name="versions-agent", status="draft")

        fn_repo.create(
            agent_id=agent.id,
            name="transform",
            code="v1",
            version=1,
            is_active=False,
        )
        fn_repo.create(
            agent_id=agent.id,
            name="transform",
            code="v2",
            version=2,
            is_active=False,
        )
        fn_repo.create(
            agent_id=agent.id,
            name="transform",
            code="v3",
            version=3,
            is_active=True,
        )

        versions = fn_repo.list_versions(agent_id=agent.id, name="transform")

        assert len(versions) == 3
        assert versions[0].version == 1
        assert versions[1].version == 2
        assert versions[2].version == 3
        active_flags = [v.is_active for v in versions]
        assert False in active_flags
        assert True in active_flags
