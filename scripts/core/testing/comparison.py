"""Run comparator — compares test runs and detects regressions."""

from typing import Any
from uuid import UUID

from scripts.core.testing.types import CaseComparison, ComparisonResult
from scripts.storage.exceptions import EntityNotFoundError
from scripts.storage.repositories.test_result import TestResultRepository
from scripts.storage.repositories.test_run import TestRunRepository

DEFAULT_THRESHOLD = 0.1


class RunComparator:
    """Compares two test runs and flags score regressions."""

    def __init__(
        self,
        test_run_repo: TestRunRepository,
        test_result_repo: TestResultRepository,
    ) -> None:
        self._test_run_repo = test_run_repo
        self._test_result_repo = test_result_repo

    def compare(
        self,
        baseline_run_id: UUID,
        current_run_id: UUID,
        thresholds: dict[str, float] | None = None,
    ) -> ComparisonResult:
        """Compare two test runs and detect regressions.

        Both runs must share the same test_set_id. Only test cases present
        in both runs are compared. A regression is flagged when
        baseline_score - current_score exceeds the threshold for that evaluator.
        """
        baseline_run = self._test_run_repo.get_by_id(baseline_run_id)
        if baseline_run is None:
            raise EntityNotFoundError(f"Baseline test run not found: {baseline_run_id}")

        current_run = self._test_run_repo.get_by_id(current_run_id)
        if current_run is None:
            raise EntityNotFoundError(f"Current test run not found: {current_run_id}")

        if baseline_run.test_set_id != current_run.test_set_id:  # type: ignore[attr-defined]
            raise ValueError(
                "Cannot compare runs from different test sets: "
                f"{baseline_run.test_set_id} vs {current_run.test_set_id}"  # type: ignore[attr-defined]
            )

        baseline_results = self._test_result_repo.list_by_run_id(baseline_run_id)
        current_results = self._test_result_repo.list_by_run_id(current_run_id)

        baseline_map = {r.test_case_id: r for r in baseline_results}  # type: ignore[attr-defined]
        current_map = {r.test_case_id: r for r in current_results}  # type: ignore[attr-defined]

        effective_thresholds = thresholds or {}
        matched_ids = set(baseline_map.keys()) & set(current_map.keys())

        cases = [
            self._compare_case(
                case_id,
                baseline_map[case_id],
                current_map[case_id],
                effective_thresholds,
            )
            for case_id in matched_ids
        ]

        total_regressions = sum(1 for c in cases if c.regressions)

        return ComparisonResult(
            baseline_run_id=baseline_run_id,
            current_run_id=current_run_id,
            cases=cases,
            total_regressions=total_regressions,
        )

    @staticmethod
    def _compare_case(
        case_id: UUID,
        baseline_result: Any,
        current_result: Any,
        thresholds: dict[str, float],
    ) -> CaseComparison:
        """Compare a single test case between baseline and current runs."""
        baseline_scores: dict[str, float] = baseline_result.scores  # type: ignore[attr-defined]
        current_scores: dict[str, float] = current_result.scores  # type: ignore[attr-defined]

        all_names = set(baseline_scores.keys()) | set(current_scores.keys())

        score_diffs: dict[str, float] = {}
        regressions: list[str] = []

        for name in all_names:
            b_score = baseline_scores.get(name, 0.0)
            c_score = current_scores.get(name, 0.0)
            diff = b_score - c_score
            score_diffs[name] = diff

            threshold = thresholds.get(name, DEFAULT_THRESHOLD)
            if diff > threshold:
                regressions.append(name)

        return CaseComparison(
            test_case_id=case_id,
            score_diffs=score_diffs,
            regressions=regressions,
        )
