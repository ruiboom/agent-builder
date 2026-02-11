"""Test runner — orchestrates test execution against a conversation agent."""

import logging
import math
from collections import defaultdict
from collections.abc import Mapping
from datetime import UTC, datetime
from typing import Any
from uuid import UUID

from scripts.core.testing.types import ConversationAgent, Evaluator
from scripts.storage.exceptions import EntityNotFoundError
from scripts.storage.repositories.test_case import TestCaseRepository
from scripts.storage.repositories.test_result import TestResultRepository
from scripts.storage.repositories.test_run import TestRunRepository
from scripts.storage.repositories.testing import TestingRepository

logger = logging.getLogger(__name__)


class TestRunner:
    """Executes test cases against an agent, scoring with evaluators."""

    def __init__(
        self,
        test_run_repo: TestRunRepository,
        test_result_repo: TestResultRepository,
        test_case_repo: TestCaseRepository,
        testing_repo: TestingRepository,
    ) -> None:
        self._test_run_repo = test_run_repo
        self._test_result_repo = test_result_repo
        self._test_case_repo = test_case_repo
        self._testing_repo = testing_repo

    def run(
        self,
        test_set_id: UUID,
        agent_id: UUID,
        agent: ConversationAgent,
        evaluators: Mapping[str, Evaluator],
    ) -> Any:
        """Execute all test cases in a test set against an agent."""
        test_set = self._testing_repo.get_by_id(test_set_id)
        if test_set is None:
            raise EntityNotFoundError(f"TestSet not found: {test_set_id}")

        test_run = self._test_run_repo.create(
            test_set_id=test_set_id,
            agent_id=agent_id,
            status="pending",
        )

        self._test_run_repo.update(
            test_run.id,  # type: ignore[attr-defined]
            status="running",
            started_at=datetime.now(UTC),
        )

        test_cases = test_set.test_cases  # type: ignore[attr-defined]
        logger.info(
            "Starting test run %s: %d cases",
            test_run.id,  # type: ignore[attr-defined]
            len(test_cases),
        )

        for test_case in test_cases:
            try:
                agent.reset()
            except Exception:
                logger.error(
                    "Agent reset failed during test run %s",
                    test_run.id,  # type: ignore[attr-defined]
                    exc_info=True,
                )
                self._test_run_repo.update(
                    test_run.id,  # type: ignore[attr-defined]
                    status="failed",
                    completed_at=datetime.now(UTC),
                )
                return test_run

            self._execute_case(test_run, test_case, agent, evaluators)

        self._test_run_repo.update(
            test_run.id,  # type: ignore[attr-defined]
            status="completed",
            completed_at=datetime.now(UTC),
        )
        logger.info("Test run %s completed", test_run.id)  # type: ignore[attr-defined]

        return test_run

    def _execute_case(
        self,
        test_run: Any,
        test_case: Any,
        agent: ConversationAgent,
        evaluators: Mapping[str, Evaluator],
    ) -> None:
        """Execute a single test case and create a TestResult."""
        transcript: list[dict[str, Any]] = []
        evaluator_scores: dict[str, list[float]] = defaultdict(list)
        last_response: str | None = None

        try:
            for turn in test_case.turns:
                role = turn["role"]
                content = turn["content"]

                if role == "user":
                    last_response = agent.send(content)
                    transcript.append({"role": "user", "content": content})
                    transcript.append(
                        {
                            "role": "assistant",
                            "content": last_response,
                        }
                    )
                elif role == "assistant":
                    expected = content
                    actual = last_response or ""

                    # Update the last transcript entry with expected
                    if transcript and transcript[-1]["role"] == "assistant":
                        transcript[-1]["expected"] = expected

                    turn_evaluators = turn.get("evaluators", [])
                    for eval_name in turn_evaluators:
                        if eval_name in evaluators:
                            score = self._safe_score(
                                evaluators[eval_name], expected, actual
                            )
                            evaluator_scores[eval_name].append(score)

        except Exception:
            logger.error(
                "Test case %s errored in run %s",
                test_case.id,
                test_run.id,
                exc_info=True,
            )
            self._test_result_repo.create(
                test_run_id=test_run.id,
                test_case_id=test_case.id,
                status="error",
                scores={},
                transcript=transcript,
            )
            return

        # Compute mean scores per evaluator
        mean_scores = self._compute_mean_scores(evaluator_scores)

        # Determine status
        status = self._determine_status(mean_scores)

        self._test_result_repo.create(
            test_run_id=test_run.id,
            test_case_id=test_case.id,
            status=status,
            scores=mean_scores,
            transcript=transcript,
        )

    @staticmethod
    def _safe_score(evaluator: Evaluator, expected: str, actual: str) -> float:
        """Score with error handling — returns NaN on exception."""
        try:
            score = evaluator.score(expected, actual)
            return max(0.0, min(1.0, score))
        except Exception:
            return float("nan")

    @staticmethod
    def _compute_mean_scores(
        evaluator_scores: dict[str, list[float]],
    ) -> dict[str, float]:
        """Compute mean score per evaluator, preserving NaN."""
        mean_scores: dict[str, float] = {}
        for name, scores in evaluator_scores.items():
            valid = [s for s in scores if not math.isnan(s)]
            if not valid and scores:
                mean_scores[name] = float("nan")
            elif valid:
                mean_scores[name] = sum(valid) / len(valid)
        return mean_scores

    @staticmethod
    def _determine_status(mean_scores: dict[str, float]) -> str:
        """Determine result status from mean scores."""
        if not mean_scores:
            return "passed"

        for score in mean_scores.values():
            if math.isnan(score) or score == 0.0:
                return "failed"

        return "passed"
