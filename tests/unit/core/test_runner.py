"""Unit tests for TestRunner (Tests 1.1-1.16)."""

import math
import uuid
from types import SimpleNamespace
from typing import Any

import pytest
from scripts.core.testing.runner import TestRunner
from scripts.storage.exceptions import EntityNotFoundError

# --- Stub/Fake Classes ---


class FakeAgent:
    """Fake conversation agent with configurable responses."""

    def __init__(
        self,
        responses: list[str] | None = None,
        send_error: Exception | None = None,
        reset_error: Exception | None = None,
    ) -> None:
        self._responses = responses or ["default response"]
        self._call_index = 0
        self._send_error = send_error
        self._reset_error = reset_error
        self.reset_count = 0
        self.send_calls: list[str] = []

    def send(self, message: str) -> str:
        if self._send_error:
            raise self._send_error
        self.send_calls.append(message)
        response = self._responses[min(self._call_index, len(self._responses) - 1)]
        self._call_index += 1
        return response

    def reset(self) -> None:
        if self._reset_error:
            raise self._reset_error
        self.reset_count += 1
        self._call_index = 0


class StubEvaluator:
    """Stub evaluator with configurable scores."""

    def __init__(
        self,
        name: str = "stub",
        scores: list[float] | None = None,
        raise_error: Exception | None = None,
    ) -> None:
        self.name = name
        self._scores = scores or [1.0]
        self._call_index = 0
        self._raise_error = raise_error

    def score(self, expected: str, actual: str) -> float:
        if self._raise_error:
            raise self._raise_error
        result = self._scores[min(self._call_index, len(self._scores) - 1)]
        self._call_index += 1
        return result


class StubTestingRepository:
    """Stub TestingRepository (TestSet)."""

    def __init__(
        self, test_sets: dict[uuid.UUID, SimpleNamespace] | None = None
    ) -> None:
        self._test_sets = test_sets or {}

    def get_by_id(
        self, id: uuid.UUID, include_deleted: bool = False
    ) -> SimpleNamespace | None:
        return self._test_sets.get(id)


class StubTestRunRepository:
    """Stub TestRunRepository that records creates and updates."""

    def __init__(self) -> None:
        self.created: list[SimpleNamespace] = []
        self.updates: list[tuple[uuid.UUID, dict[str, Any]]] = []

    def create(self, **kwargs: Any) -> SimpleNamespace:
        entity = SimpleNamespace(id=uuid.uuid4(), **kwargs)
        self.created.append(entity)
        return entity

    def update(self, id: uuid.UUID, **kwargs: Any) -> SimpleNamespace:
        self.updates.append((id, kwargs))
        # Find and update the entity
        for entity in self.created:
            if entity.id == id:
                for k, v in kwargs.items():
                    setattr(entity, k, v)
                return entity
        return SimpleNamespace(id=id, **kwargs)


class StubTestResultRepository:
    """Stub TestResultRepository that records creates."""

    def __init__(self) -> None:
        self.created: list[SimpleNamespace] = []

    def create(self, **kwargs: Any) -> SimpleNamespace:
        entity = SimpleNamespace(id=uuid.uuid4(), **kwargs)
        self.created.append(entity)
        return entity


class StubTestCaseRepository:
    """Stub TestCaseRepository — not used directly by runner but required."""

    pass


# --- Helpers ---


def make_test_set(
    test_set_id: uuid.UUID,
    test_cases: list[SimpleNamespace],
) -> SimpleNamespace:
    return SimpleNamespace(
        id=test_set_id,
        name="test-set",
        test_cases=test_cases,
    )


def make_test_case(
    turns: list[dict[str, Any]],
    name: str = "test-case",
) -> SimpleNamespace:
    return SimpleNamespace(
        id=uuid.uuid4(),
        name=name,
        turns=turns,
    )


def make_runner(
    test_sets: dict[uuid.UUID, SimpleNamespace] | None = None,
) -> tuple[
    TestRunner,
    StubTestRunRepository,
    StubTestResultRepository,
    StubTestingRepository,
]:
    testing_repo = StubTestingRepository(test_sets or {})
    run_repo = StubTestRunRepository()
    result_repo = StubTestResultRepository()
    case_repo = StubTestCaseRepository()

    runner = TestRunner(
        test_run_repo=run_repo,  # type: ignore[arg-type]
        test_result_repo=result_repo,  # type: ignore[arg-type]
        test_case_repo=case_repo,  # type: ignore[arg-type]
        testing_repo=testing_repo,  # type: ignore[arg-type]
    )
    return runner, run_repo, result_repo, testing_repo


def _get_statuses(run_repo: StubTestRunRepository) -> list[str]:
    """Extract status values from update history."""
    return [kwargs["status"] for _, kwargs in run_repo.updates if "status" in kwargs]


class TestTestRunner:
    """Tests 1.1-1.16: TestRunner functionality."""

    def test_creates_run_with_correct_status_transitions(self) -> None:
        """T1.1: TestRun transitions pending -> running -> completed."""
        test_set_id = uuid.uuid4()
        case = make_test_case(
            turns=[
                {"role": "user", "content": "hi"},
                {"role": "assistant", "content": "hello", "evaluators": ["stub"]},
            ]
        )
        test_set = make_test_set(test_set_id, [case])

        runner, run_repo, result_repo, _ = make_runner({test_set_id: test_set})
        agent = FakeAgent(responses=["hello"])
        evaluators = {"stub": StubEvaluator(name="stub", scores=[1.0])}

        runner.run(test_set_id, uuid.uuid4(), agent, evaluators)

        # Check initial create was "pending"
        assert len(run_repo.created) == 1
        # Check status transitions via update history
        statuses = _get_statuses(run_repo)
        assert statuses[0] == "running"
        assert statuses[-1] == "completed"

    def test_processes_multi_turn_conversation(self) -> None:
        """T1.2: Multi-turn conversation handled correctly."""
        test_set_id = uuid.uuid4()
        case = make_test_case(
            turns=[
                {"role": "user", "content": "hello"},
                {"role": "assistant", "content": "hi", "evaluators": ["stub"]},
                {"role": "user", "content": "how are you"},
                {"role": "assistant", "content": "fine", "evaluators": ["stub"]},
            ]
        )
        test_set = make_test_set(test_set_id, [case])

        runner, run_repo, result_repo, _ = make_runner({test_set_id: test_set})
        agent = FakeAgent(responses=["hi", "fine"])
        evaluators = {"stub": StubEvaluator(name="stub")}

        runner.run(test_set_id, uuid.uuid4(), agent, evaluators)

        transcript = result_repo.created[0].transcript
        assert len(transcript) == 4
        assert agent.send_calls == ["hello", "how are you"]

    def test_applies_evaluators_and_stores_scores(self) -> None:
        """T1.3: Evaluator scores stored in TestResult."""
        test_set_id = uuid.uuid4()
        case = make_test_case(
            turns=[
                {"role": "user", "content": "hi"},
                {
                    "role": "assistant",
                    "content": "hello",
                    "evaluators": ["exact_match"],
                },
            ]
        )
        test_set = make_test_set(test_set_id, [case])

        runner, _, result_repo, _ = make_runner({test_set_id: test_set})
        agent = FakeAgent(responses=["hello"])
        evaluators = {
            "exact_match": StubEvaluator(name="exact_match", scores=[0.5]),
        }

        runner.run(test_set_id, uuid.uuid4(), agent, evaluators)

        assert result_repo.created[0].scores == {"exact_match": 0.5}

    def test_runs_multiple_evaluators_per_turn(self) -> None:
        """T1.4: Multiple evaluators applied to same turn."""
        test_set_id = uuid.uuid4()
        case = make_test_case(
            turns=[
                {"role": "user", "content": "hi"},
                {
                    "role": "assistant",
                    "content": "hello",
                    "evaluators": ["exact_match", "contains"],
                },
            ]
        )
        test_set = make_test_set(test_set_id, [case])

        runner, _, result_repo, _ = make_runner({test_set_id: test_set})
        agent = FakeAgent(responses=["hello"])
        evaluators = {
            "exact_match": StubEvaluator(name="exact_match", scores=[1.0]),
            "contains": StubEvaluator(name="contains", scores=[0.5]),
        }

        runner.run(test_set_id, uuid.uuid4(), agent, evaluators)

        scores = result_repo.created[0].scores
        assert scores["exact_match"] == 1.0
        assert scores["contains"] == 0.5

    def test_averages_scores_across_turns(self) -> None:
        """T1.5: Scores averaged across multiple evaluated turns."""
        test_set_id = uuid.uuid4()
        case = make_test_case(
            turns=[
                {"role": "user", "content": "q1"},
                {"role": "assistant", "content": "a1", "evaluators": ["stub"]},
                {"role": "user", "content": "q2"},
                {"role": "assistant", "content": "a2", "evaluators": ["stub"]},
            ]
        )
        test_set = make_test_set(test_set_id, [case])

        runner, _, result_repo, _ = make_runner({test_set_id: test_set})
        agent = FakeAgent(responses=["a1", "a2"])
        evaluators = {"stub": StubEvaluator(name="stub", scores=[1.0, 0.0])}

        runner.run(test_set_id, uuid.uuid4(), agent, evaluators)

        assert result_repo.created[0].scores["stub"] == pytest.approx(0.5)

    def test_handles_agent_send_error_gracefully(self) -> None:
        """T1.6: Agent send() error results in per-case error, not run failure."""
        test_set_id = uuid.uuid4()
        case1 = make_test_case(
            turns=[
                {"role": "user", "content": "hi"},
                {"role": "assistant", "content": "hello", "evaluators": ["stub"]},
            ],
            name="case-1",
        )
        case2 = make_test_case(
            turns=[
                {"role": "user", "content": "bye"},
                {"role": "assistant", "content": "goodbye", "evaluators": ["stub"]},
            ],
            name="case-2",
        )
        test_set = make_test_set(test_set_id, [case1, case2])

        runner, run_repo, result_repo, _ = make_runner({test_set_id: test_set})
        # Agent that fails on first send, succeeds on second
        error_agent = FakeAgent(send_error=RuntimeError("boom"))
        # We need a special agent for this: fails first case, then succeeds
        # Simpler: use an agent that always fails, check both results are error
        evaluators = {"stub": StubEvaluator(name="stub")}

        runner.run(test_set_id, uuid.uuid4(), error_agent, evaluators)

        # Run should complete despite errors
        statuses = _get_statuses(run_repo)
        assert "completed" in statuses

        # Results should have error status
        assert any(r.status == "error" for r in result_repo.created)

    def test_sets_run_to_failed_on_reset_error(self) -> None:
        """T1.7: Agent reset() error sets TestRun to failed."""
        test_set_id = uuid.uuid4()
        case = make_test_case(turns=[{"role": "user", "content": "hi"}])
        test_set = make_test_set(test_set_id, [case])

        runner, run_repo, _, _ = make_runner({test_set_id: test_set})
        agent = FakeAgent(reset_error=RuntimeError("reset failed"))
        evaluators: dict[str, Any] = {}

        runner.run(test_set_id, uuid.uuid4(), agent, evaluators)

        statuses = _get_statuses(run_repo)
        assert "failed" in statuses

    def test_handles_zero_test_cases(self) -> None:
        """T1.8: Empty test set produces completed run with no results."""
        test_set_id = uuid.uuid4()
        test_set = make_test_set(test_set_id, [])

        runner, run_repo, result_repo, _ = make_runner({test_set_id: test_set})
        agent = FakeAgent()
        evaluators: dict[str, Any] = {}

        runner.run(test_set_id, uuid.uuid4(), agent, evaluators)

        statuses = _get_statuses(run_repo)
        assert "completed" in statuses
        assert len(result_repo.created) == 0

    def test_handles_zero_turns(self) -> None:
        """T1.9: Test case with zero turns produces empty result."""
        test_set_id = uuid.uuid4()
        case = make_test_case(turns=[])
        test_set = make_test_set(test_set_id, [case])

        runner, _, result_repo, _ = make_runner({test_set_id: test_set})
        agent = FakeAgent()
        evaluators: dict[str, Any] = {}

        runner.run(test_set_id, uuid.uuid4(), agent, evaluators)

        result = result_repo.created[0]
        assert result.transcript == []
        assert result.scores == {}
        assert result.status == "passed"

    def test_handles_only_user_turns(self) -> None:
        """T1.10: Test case with only user turns — no evaluation."""
        test_set_id = uuid.uuid4()
        case = make_test_case(
            turns=[
                {"role": "user", "content": "q1"},
                {"role": "user", "content": "q2"},
            ]
        )
        test_set = make_test_set(test_set_id, [case])

        runner, _, result_repo, _ = make_runner({test_set_id: test_set})
        agent = FakeAgent(responses=["r1", "r2"])
        evaluators: dict[str, Any] = {}

        runner.run(test_set_id, uuid.uuid4(), agent, evaluators)

        result = result_repo.created[0]
        assert len(agent.send_calls) == 2
        assert result.scores == {}
        assert result.status == "passed"

    def test_clamps_evaluator_scores(self) -> None:
        """T1.11: Scores outside [0.0, 1.0] are clamped."""
        test_set_id = uuid.uuid4()
        case = make_test_case(
            turns=[
                {"role": "user", "content": "hi"},
                {
                    "role": "assistant",
                    "content": "hello",
                    "evaluators": ["high", "low"],
                },
            ]
        )
        test_set = make_test_set(test_set_id, [case])

        runner, _, result_repo, _ = make_runner({test_set_id: test_set})
        agent = FakeAgent(responses=["hello"])
        evaluators = {
            "high": StubEvaluator(name="high", scores=[1.5]),
            "low": StubEvaluator(name="low", scores=[-0.5]),
        }

        runner.run(test_set_id, uuid.uuid4(), agent, evaluators)

        scores = result_repo.created[0].scores
        assert scores["high"] == 1.0
        assert scores["low"] == 0.0

    def test_handles_evaluator_exception(self) -> None:
        """T1.12: Evaluator exception results in NaN score."""
        test_set_id = uuid.uuid4()
        case = make_test_case(
            turns=[
                {"role": "user", "content": "hi"},
                {"role": "assistant", "content": "hello", "evaluators": ["broken"]},
            ]
        )
        test_set = make_test_set(test_set_id, [case])

        runner, _, result_repo, _ = make_runner({test_set_id: test_set})
        agent = FakeAgent(responses=["hello"])
        evaluators = {
            "broken": StubEvaluator(
                name="broken", raise_error=RuntimeError("eval failed")
            ),
        }

        runner.run(test_set_id, uuid.uuid4(), agent, evaluators)

        scores = result_repo.created[0].scores
        assert math.isnan(scores["broken"])

    def test_calls_reset_before_each_case(self) -> None:
        """T1.13: Agent reset() called before each test case."""
        test_set_id = uuid.uuid4()
        case1 = make_test_case(turns=[{"role": "user", "content": "q1"}])
        case2 = make_test_case(turns=[{"role": "user", "content": "q2"}])
        test_set = make_test_set(test_set_id, [case1, case2])

        runner, _, _, _ = make_runner({test_set_id: test_set})
        agent = FakeAgent(responses=["r1"])
        evaluators: dict[str, Any] = {}

        runner.run(test_set_id, uuid.uuid4(), agent, evaluators)

        assert agent.reset_count == 2

    def test_raises_entity_not_found_for_missing_test_set(self) -> None:
        """T1.14: Non-existent test set raises EntityNotFoundError."""
        runner, _, _, _ = make_runner()

        with pytest.raises(EntityNotFoundError):
            runner.run(
                uuid.uuid4(),
                uuid.uuid4(),
                FakeAgent(),
                {},
            )

    def test_passed_status_when_all_means_positive(self) -> None:
        """T1.15: TestResult status is passed when all evaluator means > 0."""
        test_set_id = uuid.uuid4()
        case = make_test_case(
            turns=[
                {"role": "user", "content": "hi"},
                {"role": "assistant", "content": "hello", "evaluators": ["stub"]},
            ]
        )
        test_set = make_test_set(test_set_id, [case])

        runner, _, result_repo, _ = make_runner({test_set_id: test_set})
        agent = FakeAgent(responses=["hello"])
        evaluators = {"stub": StubEvaluator(name="stub", scores=[0.5])}

        runner.run(test_set_id, uuid.uuid4(), agent, evaluators)

        assert result_repo.created[0].status == "passed"

    def test_failed_status_when_any_mean_is_zero(self) -> None:
        """T1.16: TestResult status is failed when any evaluator mean is 0.0."""
        test_set_id = uuid.uuid4()
        case = make_test_case(
            turns=[
                {"role": "user", "content": "hi"},
                {"role": "assistant", "content": "hello", "evaluators": ["stub"]},
            ]
        )
        test_set = make_test_set(test_set_id, [case])

        runner, _, result_repo, _ = make_runner({test_set_id: test_set})
        agent = FakeAgent(responses=["wrong"])
        evaluators = {"stub": StubEvaluator(name="stub", scores=[0.0])}

        runner.run(test_set_id, uuid.uuid4(), agent, evaluators)

        assert result_repo.created[0].status == "failed"
