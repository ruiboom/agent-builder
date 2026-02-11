# Layer 3: Testing Infrastructure Planning Document

**Design doc**: `/planning/layer3-testing-infrastructure-design.md`
**Status**: In Review

---

## Progress

- Phase 0: Design approved, plan under review

---

## 1. Objective

See layer3-testing-infrastructure-design.md Section 1 (Problem Statement) and Section 2.1 (Goals).

Summary: Add test execution, evaluation, test case generation, and regression comparison services on top of the Layer 1-2 foundation. Complete the repository layer for all 12 entities.

---

## 2. Scope

See layer3-testing-infrastructure-design.md Section 2 (Goals & Non-Goals) for complete scope definition.

In Scope Summary:
- Test runner — execute test cases against a `ConversationAgent` protocol, record transcripts and scores
- Evaluators — exact match, contains, semantic similarity behind an `Evaluator` protocol
- Test set generator — Jinja2 template rendering with persona dataclasses, producing `TestCase` records
- Run comparator — per-case score diffs, threshold-based regression detection, baseline marking
- `ConversationAgent` protocol for agent abstraction
- `Evaluator` protocol for pluggable scoring
- `TestCaseRepository` for TestCase CRUD
- `TestRunRepository` for TestRun CRUD + status queries
- `TestResultRepository` for TestResult CRUD + bulk create
- Domain types: `Turn`, `TranscriptEntry`, `Persona`, `CaseComparison`, `ComparisonResult`

Out of Scope Summary:
- HTTP API and routes (Layer 4)
- Frontend / Manual Test UI (deferred)
- Real LLM execution / agent wiring (Layer 4)
- LLM-as-judge evaluator (requires LLM provider decision)
- Concurrent/async test execution (optimisation)
- Authentication and authorisation (Layer 4)

---

## 3. Test Strategy Overview

### High-Level Test Areas

Layer 3 adds four service classes and three repositories. Each service has unit tests with stub/fake dependencies. Repositories use the same BaseRepository patterns tested in Layers 1-2. No integration tests are needed — all Layer 3 services operate on in-memory data or through repositories already tested at the integration level.

### Module 1: TestRunner (`scripts/core/testing/runner.py`)

**Unit tests (stub repositories, fake agent, stub evaluators):**

Test 1.1: Creates TestRun with status transitions pending → running → completed
- Setup: TestSet with 1 TestCase (1 user turn, 1 assistant turn), fake agent returns "hello", stub evaluator returns 1.0
- Expected: TestRun created with status="pending", updated to "running" with started_at, updated to "completed" with completed_at

Test 1.2: Processes multi-turn conversation correctly
- Setup: TestCase with 3 turns: user→assistant→user→assistant, fake agent returns distinct responses per call
- Expected: Transcript has 4 entries matching the conversation flow, agent.send() called twice (once per user turn)

Test 1.3: Applies evaluators to assistant turns and stores scores
- Setup: TestCase with 1 user turn + 1 assistant turn with evaluators=["exact_match"], stub evaluator returns 0.5
- Expected: TestResult.scores = {"exact_match": 0.5}

Test 1.4: Runs multiple evaluators per turn
- Setup: Assistant turn with evaluators=["exact_match", "contains"], stub evaluators return 1.0 and 0.5
- Expected: TestResult.scores = {"exact_match": 1.0, "contains": 0.5}

Test 1.5: Averages scores across multiple evaluated turns
- Setup: TestCase with 2 assistant turns, evaluator returns 1.0 for first turn, 0.0 for second
- Expected: TestResult.scores = {"exact_match": 0.5}

Test 1.6: Handles agent send() error gracefully — per-case error, not run failure
- Setup: Fake agent raises RuntimeError on send()
- Expected: TestResult.status="error", error recorded in transcript, TestRun continues to next case and completes

Test 1.7: Sets TestRun status to failed when agent reset() raises
- Setup: Fake agent raises RuntimeError on reset()
- Expected: TestRun.status="failed" with completed_at

Test 1.8: Handles test set with zero test cases
- Setup: TestSet with no TestCases
- Expected: TestRun created with status="completed", zero TestResult records

Test 1.9: Handles test case with zero turns
- Setup: TestCase with turns=[]
- Expected: TestResult with empty transcript, empty scores, status="passed"

Test 1.10: Handles test case with only user turns (no assistant turns)
- Setup: TestCase with 2 user turns, no assistant turns
- Expected: Agent send() called twice, transcript recorded, scores={}, status="passed"

Test 1.11: Clamps evaluator scores outside [0.0, 1.0]
- Setup: Stub evaluator returns 1.5, another returns -0.5
- Expected: Scores clamped to 1.0 and 0.0 respectively

Test 1.12: Handles evaluator exception gracefully
- Setup: Stub evaluator raises RuntimeError
- Expected: Score recorded as NaN for that evaluator, execution continues

Test 1.13: Calls agent.reset() before each test case
- Setup: TestSet with 2 TestCases, fake agent tracks reset() calls
- Expected: reset() called twice (once before each case)

Test 1.14: Raises EntityNotFoundError for non-existent test set
- Setup: Random UUID
- Expected: Raises EntityNotFoundError

Test 1.15: Sets TestResult.status to passed when all evaluator means > 0.0
- Setup: All evaluator means are positive
- Expected: TestResult.status="passed"

Test 1.16: Sets TestResult.status to failed when any evaluator mean is 0.0
- Setup: One evaluator mean is 0.0
- Expected: TestResult.status="failed"

### Module 2: Evaluators (`scripts/core/testing/evaluators.py`)

**Unit tests (no external dependencies except EmbeddingProvider stub):**

Test 2.1: ExactMatchEvaluator returns 1.0 for identical strings
- Setup: expected="hello", actual="hello"
- Expected: 1.0

Test 2.2: ExactMatchEvaluator returns 0.0 for different strings
- Setup: expected="hello", actual="world"
- Expected: 0.0

Test 2.3: ExactMatchEvaluator is case-sensitive
- Setup: expected="Hello", actual="hello"
- Expected: 0.0

Test 2.4: ContainsEvaluator returns 1.0 when expected substring is in actual
- Setup: expected="hello", actual="say hello world"
- Expected: 1.0

Test 2.5: ContainsEvaluator returns 0.0 when expected substring is not in actual
- Setup: expected="goodbye", actual="hello world"
- Expected: 0.0

Test 2.6: ContainsEvaluator is case-sensitive
- Setup: expected="Hello", actual="hello world"
- Expected: 0.0

Test 2.7: SemanticSimilarityEvaluator returns float in [0.0, 1.0]
- Setup: Stub EmbeddingProvider returns known vectors, expected="cat", actual="kitten"
- Expected: Float between 0.0 and 1.0 (cosine similarity of the stub vectors)

Test 2.8: SemanticSimilarityEvaluator returns 1.0 for identical texts
- Setup: Stub provider returns identical vectors for same text
- Expected: 1.0

Test 2.9: SemanticSimilarityEvaluator returns 0.0 when embedding provider fails
- Setup: Stub provider raises RuntimeError
- Expected: 0.0

Test 2.10: All evaluators have a name attribute
- Setup: Instantiate all three evaluators
- Expected: ExactMatchEvaluator.name = "exact_match", ContainsEvaluator.name = "contains", SemanticSimilarityEvaluator.name = "semantic_similarity"

### Module 3: TestSetGenerator (`scripts/core/testing/generator.py`)

**Unit tests (stub repositories):**

Test 3.1: Generates one test case per persona
- Setup: Template with `{{ persona.name }}`, 2 personas
- Expected: 2 TestCase records created

Test 3.2: Substitutes persona attributes in template
- Setup: Template `[{"role": "user", "content": "Hi I am {{ persona.name }}"}]`, persona with name="Alice"
- Expected: TestCase.turns[0]["content"] == "Hi I am Alice"

Test 3.3: Generates correct turn structure from template
- Setup: Template producing 3 turns (user, assistant, user)
- Expected: TestCase.turns has 3 entries with correct roles and content

Test 3.4: Handles persona with empty traits list
- Setup: Persona(name="Bob", traits=[], style="formal")
- Expected: TestCase created successfully, template renders with empty traits

Test 3.5: Raises ValueError when template output is not valid JSON
- Setup: Template producing "not json"
- Expected: Raises ValueError with descriptive message

Test 3.6: Raises jinja2.TemplateError on invalid template syntax
- Setup: Template with unclosed `{{ tag`
- Expected: Raises jinja2.TemplateError

Test 3.7: Names test cases using persona name
- Setup: Template with persona named "Alice"
- Expected: TestCase.name contains "Alice"

Test 3.8: Creates test cases linked to the specified test set
- Setup: Existing test_set_id
- Expected: All created TestCases have test_set_id matching the input

### Module 4: RunComparator (`scripts/core/testing/comparison.py`)

**Unit tests (stub repositories):**

Test 4.1: Computes per-case score diffs between two runs
- Setup: Baseline has case-A scores {"exact_match": 0.8}, current has {"exact_match": 0.6}
- Expected: CaseComparison with score_diffs={"exact_match": 0.2}

Test 4.2: Flags regression when diff exceeds threshold
- Setup: Baseline score 0.9, current score 0.7, threshold 0.1
- Expected: CaseComparison.regressions contains "exact_match"

Test 4.3: Does not flag regression when diff is within threshold
- Setup: Baseline score 0.9, current score 0.85, threshold 0.1
- Expected: CaseComparison.regressions is empty

Test 4.4: Handles multiple evaluators per case
- Setup: Case with exact_match (regressed) and contains (not regressed)
- Expected: Only "exact_match" in regressions

Test 4.5: Handles unmatched cases between runs — only compares matched test_case_ids
- Setup: Baseline has cases A, B; current has cases B, C
- Expected: Only case B compared, total_regressions counts only matched cases

Test 4.6: Raises ValueError when runs have different test_set_ids
- Setup: Baseline run from test_set_1, current run from test_set_2
- Expected: Raises ValueError

Test 4.7: Raises EntityNotFoundError for non-existent run ID
- Setup: Random UUID for baseline_run_id
- Expected: Raises EntityNotFoundError

Test 4.8: Returns empty comparison for runs with no overlapping cases
- Setup: Baseline has case A only, current has case B only
- Expected: ComparisonResult with empty cases list, total_regressions=0

Test 4.9: Counts total regressions across all cases
- Setup: 3 cases, 2 with regressions
- Expected: ComparisonResult.total_regressions == 2

Test 4.10: Uses default threshold of 0.1 when not specified
- Setup: Diff of 0.05 (below default), diff of 0.15 (above default)
- Expected: Only the 0.15 diff flagged as regression

### Module 5: TestCaseRepository (`scripts/storage/repositories/test_case.py`)

**Unit tests (real database):**

Test 5.1: Creates a TestCase via repository
- Setup: Valid test_set_id, name, turns
- Expected: TestCase row created with correct fields

Test 5.2: Fetches a TestCase by ID
- Expected: Returns TestCase with correct fields

Test 5.3: Lists TestCases with pagination
- Setup: 5 TestCases, list with limit=2, offset=1
- Expected: Returns 2 TestCases

Test 5.4: Soft-deletes a TestCase
- Setup: Existing TestCase, soft_delete
- Expected: deleted_at set, not returned by default queries

### Module 6: TestRunRepository (`scripts/storage/repositories/test_run.py`)

**Unit tests (real database):**

Test 6.1: Creates a TestRun via repository
- Setup: Valid test_set_id, agent_id, status="pending"
- Expected: TestRun row created with correct fields

Test 6.2: Updates TestRun status
- Setup: Existing TestRun, update status to "running"
- Expected: status field updated

Test 6.3: Lists TestRuns by agent_id
- Setup: 3 TestRuns for agent-A, 2 for agent-B, list for agent-A
- Expected: Returns 3 TestRuns

Test 6.4: Lists TestRuns by test_set_id
- Setup: 2 TestRuns for test_set-X, 1 for test_set-Y, list for test_set-X
- Expected: Returns 2 TestRuns

### Module 7: TestResultRepository (`scripts/storage/repositories/test_result.py`)

**Unit tests (real database):**

Test 7.1: Creates a TestResult via repository
- Setup: Valid test_run_id, test_case_id, status, scores, transcript
- Expected: TestResult row created with correct fields

Test 7.2: Bulk creates TestResults
- Setup: 3 TestResult dicts
- Expected: 3 TestResult rows created

Test 7.3: Lists TestResults by test_run_id
- Setup: 3 results for run-A, 2 for run-B, list for run-A
- Expected: Returns 3 TestResults

---

**Test execution order (dependency chain):**

1. Evaluators (pure functions, no repository dependencies)
2. TestCaseRepository (data layer for generator and runner)
3. TestRunRepository (data layer for runner and comparator)
4. TestResultRepository (data layer for runner and comparator)
5. TestSetGenerator (consumes repositories + Jinja2)
6. TestRunner (consumes repositories + agent + evaluators)
7. RunComparator (consumes repositories)

---

## 4. Implementation Approach

### 4.0 Decision References

| Decision | Category | Choice | Constraint | Reversibility |
| -------- | -------- | ------ | ---------- | ------------- |
| Agent abstraction | Architectural | `ConversationAgent` protocol with `send()` + `reset()` | Protocol must be runtime-checkable | Simple rollback |
| Evaluator design | Architectural | Per-turn `score(expected, actual) -> float` | Evaluator names unique per runner config | Simple rollback |
| Turn schema | Data Model | Minimal typed dicts with per-turn evaluator selection | Must be JSON-serialisable | Simple rollback |
| Test generation | Integration | Jinja2 templates + Persona dataclasses | Templates must produce valid JSON | Simple rollback |
| Regression detection | Architectural | Threshold-based per-evaluator comparison | Both runs must share same test_set_id | Simple rollback |

> Extracted from design document Section 3.2 Decision Cards and resolved open questions. Each decision's "Affects" field maps to components described below.

### 4.1 Service Layer Pattern

All Layer 3 services follow the same pattern established in Layers 1-2:
- Constructor accepts repository instances and protocol dependencies (ConversationAgent, Evaluator)
- All data access through repository methods — no direct session or query usage in services
- Services raise domain exceptions (`EntityNotFoundError`) not ORM exceptions
- Services are stateless — no instance-level caching

### 4.2 Testing Module — Types (`scripts/core/testing/types.py`)

Domain types for Layer 3 services:

```python
from dataclasses import dataclass, field
from typing import Protocol, TypedDict, runtime_checkable
from uuid import UUID


# --- Turn Schema ---

class Turn(TypedDict, total=False):
    role: str                # "user" or "assistant" (required)
    content: str             # Message content or expected response (required)
    evaluators: list[str]    # Evaluator names — assistant turns only (optional)


class TranscriptEntry(TypedDict, total=False):
    role: str                # "user" or "assistant" (required)
    content: str             # Actual content (required)
    expected: str | None     # Expected — assistant turns only (optional)


# --- Protocols ---

@runtime_checkable
class ConversationAgent(Protocol):
    def send(self, message: str) -> str: ...
    def reset(self) -> None: ...


@runtime_checkable
class Evaluator(Protocol):
    name: str
    def score(self, expected: str, actual: str) -> float: ...


# --- Persona ---

@dataclass
class Persona:
    name: str
    traits: list[str]
    style: str


# --- Comparison ---

@dataclass
class CaseComparison:
    test_case_id: UUID
    score_diffs: dict[str, float]
    regressions: list[str]


@dataclass
class ComparisonResult:
    baseline_run_id: UUID
    current_run_id: UUID
    cases: list[CaseComparison]
    total_regressions: int
```

### 4.3 TestRunner (`scripts/core/testing/runner.py`)

- Constructor: `__init__(self, test_run_repo: TestRunRepository, test_result_repo: TestResultRepository, test_case_repo: TestCaseRepository, testing_repo: TestingRepository)`
- `run(test_set_id: UUID, agent_id: UUID, agent: ConversationAgent, evaluators: dict[str, Evaluator]) -> TestRun`:
  1. Loads TestSet via `testing_repo.get_by_id()` — raises `EntityNotFoundError` if missing
  2. Creates TestRun with `status="pending"` via `test_run_repo.create()`
  3. Updates TestRun to `status="running"` with `started_at=datetime.now(UTC)` via `test_run_repo.update()`
  4. Loads TestCases for the test set (via TestSet.test_cases relationship or test_case_repo)
  5. For each TestCase:
     a. Calls `agent.reset()` — if this raises, sets TestRun to `status="failed"` and stops
     b. Initialises empty transcript and per-evaluator score lists
     c. Iterates through `turns`:
        - For `"user"` turns: calls `agent.send(content)`, appends to transcript
        - For `"assistant"` turns: the last agent response is the actual, turn content is the expected. Appends to transcript with expected. Runs evaluators named in `evaluators` field, collects scores.
     d. Computes per-evaluator mean scores, clamps to [0.0, 1.0]
     e. Determines status: `"passed"` if all evaluator means > 0.0 (or no evaluators), `"failed"` otherwise
     f. Creates TestResult via `test_result_repo.create()`
     g. On `agent.send()` error: catches, creates TestResult with `status="error"`, continues
  6. Updates TestRun to `status="completed"` with `completed_at=datetime.now(UTC)`
  7. Returns the TestRun

### 4.4 Evaluators (`scripts/core/testing/evaluators.py`)

Three concrete implementations of the `Evaluator` protocol:

**ExactMatchEvaluator:**
- `name = "exact_match"`
- `score(expected, actual) -> float`: returns 1.0 if `expected == actual`, 0.0 otherwise

**ContainsEvaluator:**
- `name = "contains"`
- `score(expected, actual) -> float`: returns 1.0 if `expected in actual`, 0.0 otherwise

**SemanticSimilarityEvaluator:**
- Constructor: `__init__(self, embedding_provider: EmbeddingProvider)`
- `name = "semantic_similarity"`
- `score(expected, actual) -> float`:
  1. Calls `embedding_provider.embed([expected, actual])` to get two vectors
  2. Computes cosine similarity: `dot(a, b) / (norm(a) * norm(b))`
  3. Clamps result to [0.0, 1.0]
  4. On error: returns 0.0

### 4.5 TestSetGenerator (`scripts/core/testing/generator.py`)

- Constructor: `__init__(self, test_case_repo: TestCaseRepository)`
- `generate(test_set_id: UUID, template: str, personas: list[Persona]) -> list[TestCase]`:
  1. Creates Jinja2 environment with `StrictUndefined`
  2. Compiles template string
  3. For each persona:
     a. Renders template with `persona=persona` as variable context
     b. Parses rendered string as JSON — raises `ValueError` if invalid
     c. Validates parsed list contains dicts with `role` and `content` keys
     d. Creates TestCase via `test_case_repo.create(test_set_id=test_set_id, name=f"Generated: {persona.name}", turns=parsed_turns)`
  4. Returns list of created TestCases

### 4.6 RunComparator (`scripts/core/testing/comparison.py`)

- Constructor: `__init__(self, test_run_repo: TestRunRepository, test_result_repo: TestResultRepository)`
- `compare(baseline_run_id: UUID, current_run_id: UUID, thresholds: dict[str, float] | None = None) -> ComparisonResult`:
  1. Loads baseline and current TestRun via `test_run_repo.get_by_id()` — raises `EntityNotFoundError` if missing
  2. Validates both runs share the same `test_set_id` — raises `ValueError` if not
  3. Loads TestResults for both runs via `test_result_repo.list_by_run_id()`
  4. Builds maps: `{test_case_id: TestResult}` for each run
  5. For each `test_case_id` present in both maps:
     a. Computes per-evaluator diffs: `baseline_score - current_score`
     b. Flags regressions: evaluator names where diff > threshold (default 0.1)
     c. Creates `CaseComparison`
  6. Returns `ComparisonResult` with all case comparisons and total regression count

### 4.7 Repository Additions

**TestCaseRepository** (`scripts/storage/repositories/test_case.py`):
- Extends `BaseRepository` with `model = TestCase`
- Inherits all CRUD from base (create, get_by_id, list, update, soft_delete)
- No custom methods — base CRUD covers all needs

**TestRunRepository** (`scripts/storage/repositories/test_run.py`):
- Extends `BaseRepository` with `model = TestRun`
- **Custom methods:**
  - `list_by_agent_id(agent_id: UUID) -> list[TestRun]` — filter by agent_id, ordered by created_at desc
  - `list_by_test_set_id(test_set_id: UUID) -> list[TestRun]` — filter by test_set_id, ordered by created_at desc

**TestResultRepository** (`scripts/storage/repositories/test_result.py`):
- Extends `BaseRepository` with `model = TestResult`
- **Custom methods:**
  - `list_by_run_id(test_run_id: UUID) -> list[TestResult]` — filter by test_run_id
  - `bulk_create(results: list[dict]) -> list[TestResult]` — batch insert TestResult rows (same pattern as `KnowledgeRepository.bulk_create_chunks`)

---

## 5. Files Affected

### New Files

- `scripts/core/testing/__init__.py` — Testing module package init (exports TestRunner, RunComparator, TestSetGenerator, evaluators)
- `scripts/core/testing/types.py` — Domain types: Turn, TranscriptEntry, ConversationAgent, Evaluator, Persona, CaseComparison, ComparisonResult
- `scripts/core/testing/runner.py` — TestRunner class with run() method
- `scripts/core/testing/evaluators.py` — ExactMatchEvaluator, ContainsEvaluator, SemanticSimilarityEvaluator
- `scripts/core/testing/generator.py` — TestSetGenerator class with generate() method
- `scripts/core/testing/comparison.py` — RunComparator class with compare() method
- `scripts/storage/repositories/test_case.py` — TestCaseRepository extending BaseRepository
- `scripts/storage/repositories/test_run.py` — TestRunRepository extending BaseRepository with custom list methods
- `scripts/storage/repositories/test_result.py` — TestResultRepository extending BaseRepository with custom list and bulk_create methods
- `tests/unit/core/test_runner.py` — TestRunner unit tests (tests 1.1-1.16)
- `tests/unit/core/test_evaluators.py` — Evaluator unit tests (tests 2.1-2.10)
- `tests/unit/core/test_generator.py` — TestSetGenerator unit tests (tests 3.1-3.8)
- `tests/unit/core/test_comparison.py` — RunComparator unit tests (tests 4.1-4.10)
- `tests/unit/storage/repositories/test_test_case.py` — TestCaseRepository tests (tests 5.1-5.4)
- `tests/unit/storage/repositories/test_test_run.py` — TestRunRepository tests (tests 6.1-6.4)
- `tests/unit/storage/repositories/test_test_result.py` — TestResultRepository tests (tests 7.1-7.3)

### Modified Files

- None. Layer 3 adds new files only. No existing code is modified.

---

## 6. Dependencies

### Python Packages

- No new packages. All dependencies already present from Layers 1-2:
  - `jinja2` — Template rendering for test case generation
  - `sentence-transformers` — EmbeddingProvider for semantic similarity evaluator
  - `sqlalchemy>=2.0` — Repository layer
  - `pytest` — Test framework

### Environment Variables

- `DATABASE_URL` — PostgreSQL connection string. Already defined in Layer 1. Required for repository tests.
- No new environment variables.

### External Services

- None. All Layer 3 services run locally.

---

## 7. Execution Plan

```
Phase 1: Test Manifest     → Human approval required
Phase 2: Red State         → Human review required
Phase 3: Green State       → Human review required
Phase 4: Refactor          → Human decision required
Phase 5: Documentation     → Human sign-off required
```

**Invocation:** "Run Phase [N]" or "Execute Phase [N]: [Name]"

---

## 8. Type Definitions

```python
# scripts/core/testing/types.py

class Turn(TypedDict, total=False):
    role: str
    content: str
    evaluators: list[str]

class TranscriptEntry(TypedDict, total=False):
    role: str
    content: str
    expected: str | None

@runtime_checkable
class ConversationAgent(Protocol):
    def send(self, message: str) -> str: ...
    def reset(self) -> None: ...

@runtime_checkable
class Evaluator(Protocol):
    name: str
    def score(self, expected: str, actual: str) -> float: ...

@dataclass
class Persona:
    name: str
    traits: list[str]
    style: str

@dataclass
class CaseComparison:
    test_case_id: UUID
    score_diffs: dict[str, float]
    regressions: list[str]

@dataclass
class ComparisonResult:
    baseline_run_id: UUID
    current_run_id: UUID
    cases: list[CaseComparison]
    total_regressions: int
```

---

## 9. API Contracts

N/A — Layer 3 has no HTTP API. All services consumed programmatically.

---

## Completion Criteria

- [ ] All in-scope behaviours implemented: TestRunner, ExactMatchEvaluator, ContainsEvaluator, SemanticSimilarityEvaluator, TestSetGenerator, RunComparator, TestCaseRepository, TestRunRepository, TestResultRepository, domain types
- [ ] All 51 test scenarios passing (tests 1.1-1.16, 2.1-2.10, 3.1-3.8, 4.1-4.10, 5.1-5.4, 6.1-6.4, 7.1-7.3)
- [ ] Quality gates pass: `ruff check scripts/ tests/`, `mypy scripts/ tests/`, `black --check scripts/ tests/`
- [ ] Coverage thresholds met: lines 90%, branches 70% (`pytest --cov --cov-report=term-missing`)
- [ ] All new files under 500 lines, all functions under 75 lines
- [ ] Combined test suite passes: all Layer 1 + Layer 2 + Layer 3 tests green

---

## Phase Summary

```
Phase 1: Write tests (Red)    — 51 tests, all failing
Phase 2: Implement (Green)    — All tests passing
Phase 3: Refactor             — Clean up, extract, simplify
Phase 4: Documentation        — Update CLAUDE.md, planning docs
```
