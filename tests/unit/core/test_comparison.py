"""Unit tests for RunComparator (Tests 4.1-4.10)."""

import uuid
from types import SimpleNamespace

import pytest
from scripts.core.testing.comparison import RunComparator
from scripts.storage.exceptions import EntityNotFoundError

# --- Stub Repositories ---


class StubTestRunRepository:
    """Stub repository that returns pre-configured test runs."""

    def __init__(self, runs: dict[uuid.UUID, SimpleNamespace] | None = None) -> None:
        self._runs = runs or {}

    def get_by_id(
        self, id: uuid.UUID, include_deleted: bool = False
    ) -> SimpleNamespace | None:
        return self._runs.get(id)


class StubTestResultRepository:
    """Stub repository that returns pre-configured test results."""

    def __init__(
        self, results_by_run: dict[uuid.UUID, list[SimpleNamespace]] | None = None
    ) -> None:
        self._results_by_run = results_by_run or {}

    def list_by_run_id(self, test_run_id: uuid.UUID) -> list[SimpleNamespace]:
        return self._results_by_run.get(test_run_id, [])


# --- Helpers ---


def make_run(
    run_id: uuid.UUID,
    test_set_id: uuid.UUID,
    agent_id: uuid.UUID | None = None,
) -> SimpleNamespace:
    return SimpleNamespace(
        id=run_id,
        test_set_id=test_set_id,
        agent_id=agent_id or uuid.uuid4(),
        status="completed",
    )


def make_result(
    test_case_id: uuid.UUID,
    scores: dict[str, float],
) -> SimpleNamespace:
    return SimpleNamespace(
        id=uuid.uuid4(),
        test_case_id=test_case_id,
        scores=scores,
        status="passed",
    )


class TestRunComparator:
    """Tests 4.1-4.10: RunComparator functionality."""

    def test_computes_per_case_score_diffs(self) -> None:
        """T4.1: Computes correct score diffs between runs."""
        test_set_id = uuid.uuid4()
        baseline_id = uuid.uuid4()
        current_id = uuid.uuid4()
        case_id = uuid.uuid4()

        run_repo = StubTestRunRepository(
            {
                baseline_id: make_run(baseline_id, test_set_id),
                current_id: make_run(current_id, test_set_id),
            }
        )
        result_repo = StubTestResultRepository(
            {
                baseline_id: [make_result(case_id, {"exact_match": 0.8})],
                current_id: [make_result(case_id, {"exact_match": 0.6})],
            }
        )

        comparator = RunComparator(run_repo, result_repo)  # type: ignore[arg-type]
        result = comparator.compare(baseline_id, current_id)

        assert len(result.cases) == 1
        assert result.cases[0].score_diffs["exact_match"] == pytest.approx(0.2)

    def test_flags_regression_exceeding_threshold(self) -> None:
        """T4.2: Flags regression when diff > threshold."""
        test_set_id = uuid.uuid4()
        baseline_id = uuid.uuid4()
        current_id = uuid.uuid4()
        case_id = uuid.uuid4()

        run_repo = StubTestRunRepository(
            {
                baseline_id: make_run(baseline_id, test_set_id),
                current_id: make_run(current_id, test_set_id),
            }
        )
        result_repo = StubTestResultRepository(
            {
                baseline_id: [make_result(case_id, {"exact_match": 0.9})],
                current_id: [make_result(case_id, {"exact_match": 0.7})],
            }
        )

        comparator = RunComparator(run_repo, result_repo)  # type: ignore[arg-type]
        result = comparator.compare(
            baseline_id, current_id, thresholds={"exact_match": 0.1}
        )

        assert "exact_match" in result.cases[0].regressions

    def test_no_regression_within_threshold(self) -> None:
        """T4.3: No regression when diff <= threshold."""
        test_set_id = uuid.uuid4()
        baseline_id = uuid.uuid4()
        current_id = uuid.uuid4()
        case_id = uuid.uuid4()

        run_repo = StubTestRunRepository(
            {
                baseline_id: make_run(baseline_id, test_set_id),
                current_id: make_run(current_id, test_set_id),
            }
        )
        result_repo = StubTestResultRepository(
            {
                baseline_id: [make_result(case_id, {"exact_match": 0.9})],
                current_id: [make_result(case_id, {"exact_match": 0.85})],
            }
        )

        comparator = RunComparator(run_repo, result_repo)  # type: ignore[arg-type]
        result = comparator.compare(
            baseline_id, current_id, thresholds={"exact_match": 0.1}
        )

        assert result.cases[0].regressions == []

    def test_handles_multiple_evaluators(self) -> None:
        """T4.4: Correctly flags only regressed evaluators."""
        test_set_id = uuid.uuid4()
        baseline_id = uuid.uuid4()
        current_id = uuid.uuid4()
        case_id = uuid.uuid4()

        run_repo = StubTestRunRepository(
            {
                baseline_id: make_run(baseline_id, test_set_id),
                current_id: make_run(current_id, test_set_id),
            }
        )
        result_repo = StubTestResultRepository(
            {
                baseline_id: [
                    make_result(case_id, {"exact_match": 0.9, "contains": 0.8})
                ],
                current_id: [
                    make_result(case_id, {"exact_match": 0.5, "contains": 0.75})
                ],
            }
        )

        comparator = RunComparator(run_repo, result_repo)  # type: ignore[arg-type]
        result = comparator.compare(
            baseline_id,
            current_id,
            thresholds={"exact_match": 0.1, "contains": 0.1},
        )

        assert "exact_match" in result.cases[0].regressions
        assert "contains" not in result.cases[0].regressions

    def test_only_compares_matched_cases(self) -> None:
        """T4.5: Only test_case_ids present in both runs are compared."""
        test_set_id = uuid.uuid4()
        baseline_id = uuid.uuid4()
        current_id = uuid.uuid4()
        case_a = uuid.uuid4()
        case_b = uuid.uuid4()
        case_c = uuid.uuid4()

        run_repo = StubTestRunRepository(
            {
                baseline_id: make_run(baseline_id, test_set_id),
                current_id: make_run(current_id, test_set_id),
            }
        )
        result_repo = StubTestResultRepository(
            {
                baseline_id: [
                    make_result(case_a, {"exact_match": 0.9}),
                    make_result(case_b, {"exact_match": 0.8}),
                ],
                current_id: [
                    make_result(case_b, {"exact_match": 0.7}),
                    make_result(case_c, {"exact_match": 0.6}),
                ],
            }
        )

        comparator = RunComparator(run_repo, result_repo)  # type: ignore[arg-type]
        result = comparator.compare(baseline_id, current_id)

        assert len(result.cases) == 1
        assert result.cases[0].test_case_id == case_b

    def test_raises_value_error_for_different_test_sets(self) -> None:
        """T4.6: Raises ValueError when runs have different test_set_ids."""
        baseline_id = uuid.uuid4()
        current_id = uuid.uuid4()

        run_repo = StubTestRunRepository(
            {
                baseline_id: make_run(baseline_id, uuid.uuid4()),
                current_id: make_run(current_id, uuid.uuid4()),
            }
        )
        result_repo = StubTestResultRepository()

        comparator = RunComparator(run_repo, result_repo)  # type: ignore[arg-type]

        with pytest.raises(ValueError):
            comparator.compare(baseline_id, current_id)

    def test_raises_entity_not_found_for_missing_run(self) -> None:
        """T4.7: Raises EntityNotFoundError for non-existent run."""
        run_repo = StubTestRunRepository()
        result_repo = StubTestResultRepository()

        comparator = RunComparator(run_repo, result_repo)  # type: ignore[arg-type]

        with pytest.raises(EntityNotFoundError):
            comparator.compare(uuid.uuid4(), uuid.uuid4())

    def test_empty_comparison_for_no_overlapping_cases(self) -> None:
        """T4.8: Empty cases list when no test_case_ids overlap."""
        test_set_id = uuid.uuid4()
        baseline_id = uuid.uuid4()
        current_id = uuid.uuid4()

        run_repo = StubTestRunRepository(
            {
                baseline_id: make_run(baseline_id, test_set_id),
                current_id: make_run(current_id, test_set_id),
            }
        )
        result_repo = StubTestResultRepository(
            {
                baseline_id: [make_result(uuid.uuid4(), {"exact_match": 0.9})],
                current_id: [make_result(uuid.uuid4(), {"exact_match": 0.7})],
            }
        )

        comparator = RunComparator(run_repo, result_repo)  # type: ignore[arg-type]
        result = comparator.compare(baseline_id, current_id)

        assert result.cases == []
        assert result.total_regressions == 0

    def test_counts_total_regressions_across_cases(self) -> None:
        """T4.9: total_regressions counts cases with any regression."""
        test_set_id = uuid.uuid4()
        baseline_id = uuid.uuid4()
        current_id = uuid.uuid4()
        case_a = uuid.uuid4()
        case_b = uuid.uuid4()
        case_c = uuid.uuid4()

        run_repo = StubTestRunRepository(
            {
                baseline_id: make_run(baseline_id, test_set_id),
                current_id: make_run(current_id, test_set_id),
            }
        )
        result_repo = StubTestResultRepository(
            {
                baseline_id: [
                    make_result(case_a, {"exact_match": 0.9}),
                    make_result(case_b, {"exact_match": 0.9}),
                    make_result(case_c, {"exact_match": 0.5}),
                ],
                current_id: [
                    make_result(case_a, {"exact_match": 0.5}),  # regressed
                    make_result(case_b, {"exact_match": 0.5}),  # regressed
                    make_result(case_c, {"exact_match": 0.45}),  # within threshold
                ],
            }
        )

        comparator = RunComparator(run_repo, result_repo)  # type: ignore[arg-type]
        result = comparator.compare(
            baseline_id, current_id, thresholds={"exact_match": 0.1}
        )

        assert result.total_regressions == 2

    def test_uses_default_threshold(self) -> None:
        """T4.10: Default threshold of 0.1 when not specified."""
        test_set_id = uuid.uuid4()
        baseline_id = uuid.uuid4()
        current_id = uuid.uuid4()
        case_a = uuid.uuid4()
        case_b = uuid.uuid4()

        run_repo = StubTestRunRepository(
            {
                baseline_id: make_run(baseline_id, test_set_id),
                current_id: make_run(current_id, test_set_id),
            }
        )
        result_repo = StubTestResultRepository(
            {
                baseline_id: [
                    make_result(case_a, {"exact_match": 0.5}),
                    make_result(case_b, {"exact_match": 0.5}),
                ],
                current_id: [
                    make_result(case_a, {"exact_match": 0.45}),
                    make_result(case_b, {"exact_match": 0.35}),
                ],
            }
        )

        comparator = RunComparator(run_repo, result_repo)  # type: ignore[arg-type]
        result = comparator.compare(baseline_id, current_id)

        # Only case_b should be flagged
        regressed_cases = [c for c in result.cases if c.regressions]
        assert len(regressed_cases) == 1
        assert regressed_cases[0].test_case_id == case_b
