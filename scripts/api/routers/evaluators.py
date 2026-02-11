"""Evaluator listing endpoint."""

from typing import Any

from fastapi import APIRouter, Depends

from scripts.api.dependencies import get_evaluator_registry
from scripts.api.schemas.evaluators import EvaluatorListResponse

router = APIRouter(prefix="/api/evaluators", tags=["evaluators"])

EVALUATOR_DESCRIPTIONS: dict[str, str] = {
    "exact_match": "Returns 1.0 if actual equals expected, 0.0 otherwise",
    "contains": "Returns 1.0 if expected substring found in actual, 0.0 otherwise",
}


@router.get("", response_model=EvaluatorListResponse)
def list_evaluators(
    registry: Any = Depends(get_evaluator_registry),
) -> dict[str, Any]:
    """List available evaluators."""
    items = [
        {"name": name, "description": EVALUATOR_DESCRIPTIONS.get(name, "")}
        for name in registry
    ]
    return {"items": items, "total": len(items)}
