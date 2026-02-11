"""Domain types for the testing infrastructure."""

from dataclasses import dataclass, field
from typing import Protocol, TypedDict, runtime_checkable
from uuid import UUID

# --- Turn Schema ---


class Turn(TypedDict, total=False):
    """A single turn in a test case conversation.

    Attributes:
        role: Either "user" or "assistant".
        content: The message content (user) or expected response (assistant).
        evaluators: Evaluator names to apply (assistant turns only).
    """

    role: str
    content: str
    evaluators: list[str]


class TranscriptEntry(TypedDict, total=False):
    """A single entry in a test result transcript.

    Attributes:
        role: Either "user" or "assistant".
        content: The actual content sent or received.
        expected: The expected content (assistant turns only).
    """

    role: str
    content: str
    expected: str | None


# --- Protocols ---


@runtime_checkable
class ConversationAgent(Protocol):
    """Abstract interface for agent interaction during test execution."""

    def send(self, message: str) -> str:
        """Send a message and return the agent response."""
        ...

    def reset(self) -> None:
        """Reset conversation state between test cases."""
        ...


@runtime_checkable
class Evaluator(Protocol):
    """Abstract interface for response scoring."""

    name: str

    def score(self, expected: str, actual: str) -> float:
        """Score an actual response against an expected response.

        Returns a float in [0.0, 1.0].
        """
        ...


# --- Persona ---


@dataclass
class Persona:
    """A persona definition for test case generation.

    Attributes:
        name: The persona name.
        traits: A list of character traits.
        style: The speaking or writing style.
    """

    name: str
    traits: list[str]
    style: str


# --- Comparison ---


@dataclass
class CaseComparison:
    """Per-case score comparison between two test runs.

    Attributes:
        test_case_id: The test case being compared.
        score_diffs: Per-evaluator score differences (baseline - current).
        regressions: Evaluator names where the diff exceeded the threshold.
    """

    test_case_id: UUID
    score_diffs: dict[str, float]
    regressions: list[str] = field(default_factory=list)


@dataclass
class ComparisonResult:
    """Result of comparing two test runs.

    Attributes:
        baseline_run_id: The baseline run ID.
        current_run_id: The current run ID.
        cases: Per-case comparisons.
        total_regressions: Total number of cases with regressions.
    """

    baseline_run_id: UUID
    current_run_id: UUID
    cases: list[CaseComparison]
    total_regressions: int
