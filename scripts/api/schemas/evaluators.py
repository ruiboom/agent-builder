"""Evaluator listing Pydantic schemas."""

from pydantic import BaseModel


class EvaluatorInfo(BaseModel):
    """Schema for a single evaluator's information."""

    name: str
    description: str


class EvaluatorListResponse(BaseModel):
    """Response schema for listing available evaluators."""

    items: list[EvaluatorInfo]
    total: int
