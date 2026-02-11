"""Unit tests for TestResultRepository (Tests 7.1-7.3)."""

from scripts.models.testing import TestCase, TestRun
from scripts.storage.repositories.test_result import TestResultRepository


class TestTestResultRepository:
    """Tests 7.1-7.3: TestResultRepository CRUD and custom methods."""

    def _create_run_and_case(self, db_session, create_test_set, create_agent):
        """Helper to create a TestRun and TestCase for result tests."""
        agent = create_agent()
        test_set = create_test_set(agent_id=agent.id)

        test_case = TestCase(
            test_set_id=test_set.id,
            name="case-1",
            turns=[],
        )
        db_session.add(test_case)
        db_session.flush()

        test_run = TestRun(
            test_set_id=test_set.id,
            agent_id=agent.id,
            status="completed",
        )
        db_session.add(test_run)
        db_session.flush()

        return test_run, test_case

    def test_creates_test_result(self, db_session, create_test_set, create_agent):
        """T7.1: Creates a TestResult with correct fields."""
        test_run, test_case = self._create_run_and_case(
            db_session, create_test_set, create_agent
        )
        repo = TestResultRepository(db_session)

        scores = {"exact_match": 0.8, "contains": 1.0}
        transcript = [
            {"role": "user", "content": "hi"},
            {
                "role": "assistant",
                "content": "hello",
                "expected": "hello",
            },
        ]

        entity = repo.create(
            test_run_id=test_run.id,
            test_case_id=test_case.id,
            status="passed",
            scores=scores,
            transcript=transcript,
        )

        assert entity.status == "passed"
        assert entity.scores == scores
        assert entity.transcript == transcript

    def test_bulk_creates_results(self, db_session, create_test_set, create_agent):
        """T7.2: Bulk creates TestResult records."""
        test_run, test_case = self._create_run_and_case(
            db_session, create_test_set, create_agent
        )

        # Create additional test cases
        case2 = TestCase(
            test_set_id=test_case.test_set_id,
            name="case-2",
            turns=[],
        )
        case3 = TestCase(
            test_set_id=test_case.test_set_id,
            name="case-3",
            turns=[],
        )
        db_session.add_all([case2, case3])
        db_session.flush()

        repo = TestResultRepository(db_session)

        results_data = [
            {
                "test_run_id": test_run.id,
                "test_case_id": test_case.id,
                "status": "passed",
                "scores": {"exact_match": 1.0},
                "transcript": [],
            },
            {
                "test_run_id": test_run.id,
                "test_case_id": case2.id,
                "status": "failed",
                "scores": {"exact_match": 0.0},
                "transcript": [],
            },
            {
                "test_run_id": test_run.id,
                "test_case_id": case3.id,
                "status": "passed",
                "scores": {"exact_match": 0.7},
                "transcript": [],
            },
        ]

        created = repo.bulk_create(results_data)

        assert len(created) == 3

    def test_lists_by_run_id(self, db_session, create_test_set, create_agent):
        """T7.3: Lists TestResults filtered by test_run_id."""
        agent = create_agent()
        test_set = create_test_set(agent_id=agent.id)

        case = TestCase(test_set_id=test_set.id, name="case", turns=[])
        db_session.add(case)
        db_session.flush()

        run_a = TestRun(
            test_set_id=test_set.id,
            agent_id=agent.id,
            status="completed",
        )
        run_b = TestRun(
            test_set_id=test_set.id,
            agent_id=agent.id,
            status="completed",
        )
        db_session.add_all([run_a, run_b])
        db_session.flush()

        repo = TestResultRepository(db_session)

        # Create 3 results for run_a, 2 for run_b
        for _ in range(3):
            repo.create(
                test_run_id=run_a.id,
                test_case_id=case.id,
                status="passed",
                scores={},
                transcript=[],
            )
        for _ in range(2):
            repo.create(
                test_run_id=run_b.id,
                test_case_id=case.id,
                status="passed",
                scores={},
                transcript=[],
            )

        results = repo.list_by_run_id(run_a.id)

        assert len(results) == 3
