"""TestRun endpoints — start run, list, get detail, compare."""

from typing import Any
from uuid import UUID

from fastapi import APIRouter, Depends

from scripts.api.dependencies import (
    get_agent_repo,
    get_evaluator_registry,
    get_graph_agent_factory,
    get_run_comparator,
    get_test_run_repo,
    get_test_runner,
)
from scripts.api.schemas.test_runs import (
    CompareRequest,
    ComparisonResultResponse,
    TestRunCreate,
    TestRunListResponse,
    TestRunResponse,
)
from scripts.storage.exceptions import EntityNotFoundError

router = APIRouter(prefix="/api/test-runs", tags=["test-runs"])


@router.post("", status_code=201, response_model=TestRunResponse)
def create_test_run(
    body: TestRunCreate,
    runner: Any = Depends(get_test_runner),
    agent_repo: Any = Depends(get_agent_repo),
    graph_agent_factory: Any = Depends(get_graph_agent_factory),
    evaluator_registry: Any = Depends(get_evaluator_registry),
) -> Any:
    """Start a test run."""
    agent = agent_repo.get_by_id(body.agent_id)
    if agent is None:
        raise EntityNotFoundError(f"Agent {body.agent_id} not found")

    unknown = [n for n in body.evaluator_names if n not in evaluator_registry]
    if unknown:
        raise ValueError(f"Unknown evaluator names: {unknown}")

    try:
        graph_agent = graph_agent_factory(body.agent_id)
    except ValueError:
        raise

    evaluators = {n: evaluator_registry[n] for n in body.evaluator_names}

    return runner.run(
        test_set_id=body.test_set_id,
        agent_id=body.agent_id,
        agent=graph_agent,
        evaluators=evaluators,
    )


@router.get("", response_model=TestRunListResponse)
def list_test_runs(
    test_set_id: UUID | None = None,
    agent_id: UUID | None = None,
    repo: Any = Depends(get_test_run_repo),
) -> dict[str, Any]:
    """List test runs with optional filters."""
    if test_set_id is not None:
        runs = repo.list_by_test_set_id(test_set_id)
    elif agent_id is not None:
        runs = repo.list_by_agent_id(agent_id)
    else:
        runs = repo.list()
    return {"items": runs, "total": len(runs)}


@router.get("/{run_id}", response_model=TestRunResponse)
def get_test_run(
    run_id: UUID,
    repo: Any = Depends(get_test_run_repo),
) -> Any:
    """Get a test run by ID."""
    run = repo.get_by_id(run_id)
    if run is None:
        raise EntityNotFoundError(f"TestRun {run_id} not found")
    return run


@router.post("/compare", response_model=ComparisonResultResponse)
def compare_test_runs(
    body: CompareRequest,
    comparator: Any = Depends(get_run_comparator),
) -> Any:
    """Compare two test runs."""
    result = comparator.compare(
        baseline_run_id=body.baseline_run_id,
        current_run_id=body.current_run_id,
        thresholds=body.thresholds,
    )
    return {
        "baseline_run_id": result.baseline_run_id,
        "current_run_id": result.current_run_id,
        "cases": [
            {
                "test_case_id": c.test_case_id,
                "score_diffs": c.score_diffs,
                "regressions": c.regressions,
            }
            for c in result.cases
        ],
        "total_regressions": result.total_regressions,
    }
