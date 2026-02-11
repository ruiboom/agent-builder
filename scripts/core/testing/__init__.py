"""Testing module — test execution, evaluation, generation, and comparison."""

from scripts.core.testing.comparison import RunComparator
from scripts.core.testing.evaluators import (
    ContainsEvaluator,
    ExactMatchEvaluator,
    SemanticSimilarityEvaluator,
)
from scripts.core.testing.generator import TestSetGenerator
from scripts.core.testing.runner import TestRunner
from scripts.core.testing.types import (
    CaseComparison,
    ComparisonResult,
    ConversationAgent,
    Evaluator,
    Persona,
    TranscriptEntry,
    Turn,
)

__all__ = [
    "CaseComparison",
    "ComparisonResult",
    "ContainsEvaluator",
    "ConversationAgent",
    "Evaluator",
    "ExactMatchEvaluator",
    "Persona",
    "RunComparator",
    "SemanticSimilarityEvaluator",
    "TestRunner",
    "TestSetGenerator",
    "TranscriptEntry",
    "Turn",
]
