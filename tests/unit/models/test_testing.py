"""Tests for TestSet, TestCase, TestRun, and TestResult models."""

import uuid

from scripts.models.testing import TestCase, TestResult, TestRun, TestSet


class TestTestSetModel:
    """Tests for TestSet entity creation."""

    def test_create_test_set_with_required_fields(self, db_session, create_agent):
        """Test 6.1: Create TestSet with required fields."""
        agent = create_agent()
        ts = TestSet(agent_id=agent.id, name="smoke tests")
        db_session.add(ts)
        db_session.flush()

        assert ts.id is not None
        assert isinstance(ts.id, uuid.UUID)


class TestTestCaseModel:
    """Tests for TestCase entity creation."""

    def test_create_test_case_with_turns_as_jsonb(self, db_session, create_test_set):
        """Test 6.2: Create TestCase with turns as JSONB."""
        ts = create_test_set()
        tc = TestCase(
            test_set_id=ts.id,
            name="greeting flow",
            turns=[{"role": "user", "content": "hello"}],
        )
        db_session.add(tc)
        db_session.flush()
        db_session.expire(tc)

        assert tc.turns == [{"role": "user", "content": "hello"}]

    def test_test_case_with_empty_turns_list(self, db_session, create_test_set):
        """Test 6.7: TestCase with empty turns list."""
        ts = create_test_set()
        tc = TestCase(test_set_id=ts.id, name="empty", turns=[])
        db_session.add(tc)
        db_session.flush()
        db_session.expire(tc)

        assert tc.turns == []


class TestTestRunModel:
    """Tests for TestRun entity creation."""

    def test_create_test_run_with_required_fields(
        self, db_session, create_agent, create_test_set
    ):
        """Test 6.3: Create TestRun with required fields."""
        agent = create_agent()
        ts = create_test_set(agent_id=agent.id)
        run = TestRun(test_set_id=ts.id, agent_id=agent.id, status="pending")
        db_session.add(run)
        db_session.flush()

        assert run.id is not None
        assert isinstance(run.id, uuid.UUID)
        assert run.started_at is None
        assert run.completed_at is None


class TestTestResultModel:
    """Tests for TestResult entity creation."""

    def test_create_test_result_with_scores_and_transcript(
        self, db_session, create_agent, create_test_set
    ):
        """Test 6.4: Create TestResult with scores and transcript."""
        agent = create_agent()
        ts = create_test_set(agent_id=agent.id)
        tc = TestCase(
            test_set_id=ts.id,
            name="case1",
            turns=[{"role": "user", "content": "hi"}],
        )
        db_session.add(tc)
        db_session.flush()

        run = TestRun(test_set_id=ts.id, agent_id=agent.id, status="completed")
        db_session.add(run)
        db_session.flush()

        result = TestResult(
            test_run_id=run.id,
            test_case_id=tc.id,
            status="passed",
            scores={"accuracy": 0.95},
            transcript=[{"role": "assistant", "content": "Hi"}],
        )
        db_session.add(result)
        db_session.flush()
        db_session.expire(result)

        assert result.scores == {"accuracy": 0.95}
        assert result.transcript == [{"role": "assistant", "content": "Hi"}]


class TestTestingRelationships:
    """Tests for testing model relationships."""

    def test_test_set_test_case_one_to_many(self, db_session, create_test_set):
        """Test 6.5: TestSet-TestCase one-to-many relationship."""
        ts = create_test_set()
        tc1 = TestCase(test_set_id=ts.id, name="case1", turns=[])
        tc2 = TestCase(test_set_id=ts.id, name="case2", turns=[])
        db_session.add_all([tc1, tc2])
        db_session.flush()
        db_session.expire_all()

        assert len(ts.test_cases) == 2

    def test_test_run_test_result_one_to_many(
        self, db_session, create_agent, create_test_set
    ):
        """Test 6.6: TestRun-TestResult one-to-many relationship."""
        agent = create_agent()
        ts = create_test_set(agent_id=agent.id)
        tc1 = TestCase(test_set_id=ts.id, name="case1", turns=[])
        tc2 = TestCase(test_set_id=ts.id, name="case2", turns=[])
        db_session.add_all([tc1, tc2])
        db_session.flush()

        run = TestRun(test_set_id=ts.id, agent_id=agent.id, status="completed")
        db_session.add(run)
        db_session.flush()

        r1 = TestResult(
            test_run_id=run.id,
            test_case_id=tc1.id,
            status="passed",
            scores={},
            transcript=[],
        )
        r2 = TestResult(
            test_run_id=run.id,
            test_case_id=tc2.id,
            status="failed",
            scores={},
            transcript=[],
        )
        db_session.add_all([r1, r2])
        db_session.flush()
        db_session.expire_all()

        assert len(run.results) == 2
