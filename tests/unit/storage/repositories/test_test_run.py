"""Unit tests for TestRunRepository (Tests 6.1-6.4)."""

from scripts.storage.repositories.test_run import TestRunRepository


class TestTestRunRepository:
    """Tests 6.1-6.4: TestRunRepository CRUD and custom queries."""

    def test_creates_test_run(self, db_session, create_test_set, create_agent):
        """T6.1: Creates a TestRun with correct fields."""
        test_set = create_test_set()
        agent = create_agent()
        repo = TestRunRepository(db_session)

        entity = repo.create(
            test_set_id=test_set.id,
            agent_id=agent.id,
            status="pending",
        )

        assert entity.status == "pending"
        assert entity.test_set_id == test_set.id
        assert entity.agent_id == agent.id

    def test_updates_status(self, db_session, create_test_set, create_agent):
        """T6.2: Updates TestRun status field."""
        test_set = create_test_set()
        agent = create_agent()
        repo = TestRunRepository(db_session)

        created = repo.create(
            test_set_id=test_set.id,
            agent_id=agent.id,
            status="pending",
        )

        updated = repo.update(created.id, status="running")

        assert updated.status == "running"

    def test_lists_by_agent_id(self, db_session, create_test_set, create_agent):
        """T6.3: Lists TestRuns filtered by agent_id."""
        test_set = create_test_set()
        agent_a = create_agent()
        agent_b = create_agent()
        repo = TestRunRepository(db_session)

        for _ in range(3):
            repo.create(
                test_set_id=test_set.id,
                agent_id=agent_a.id,
                status="completed",
            )
        for _ in range(2):
            repo.create(
                test_set_id=test_set.id,
                agent_id=agent_b.id,
                status="completed",
            )

        results = repo.list_by_agent_id(agent_a.id)

        assert len(results) == 3
        for r in results:
            assert r.agent_id == agent_a.id

    def test_lists_by_test_set_id(self, db_session, create_test_set, create_agent):
        """T6.4: Lists TestRuns filtered by test_set_id."""
        agent = create_agent()
        ts_x = create_test_set(agent_id=agent.id, name="set-x")
        ts_y = create_test_set(agent_id=agent.id, name="set-y")
        repo = TestRunRepository(db_session)

        for _ in range(2):
            repo.create(
                test_set_id=ts_x.id,
                agent_id=agent.id,
                status="completed",
            )
        repo.create(
            test_set_id=ts_y.id,
            agent_id=agent.id,
            status="completed",
        )

        results = repo.list_by_test_set_id(ts_x.id)

        assert len(results) == 2
        for r in results:
            assert r.test_set_id == ts_x.id
