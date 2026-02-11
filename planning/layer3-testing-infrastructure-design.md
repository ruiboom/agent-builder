# Layer 3: Testing Infrastructure Design Document

**Status**: In Review

---

## 1. Problem Statement

### 1.1 Current Situation

Layers 1-2 provide data persistence, graph validation/compilation, knowledge ingestion/embedding, and prompt versioning. The testing data models exist (`TestSet`, `TestCase`, `TestRun`, `TestResult`) with repository CRUD, but no logic operates on them. There is no way to:

- Execute an agent against a set of test cases and record outcomes
- Score or evaluate agent responses against expected outputs
- Generate synthetic test data from templates and personas
- Compare test runs to detect performance regressions

**Evidence:**

- `TestingRepository` wraps `TestSet` with base CRUD only — no repositories exist for `TestRun`, `TestResult`, or `TestCase` individually
- `TestCase.turns` stores a JSONB list but no schema defines what a turn looks like — no validation, no processing
- `TestResult.scores` stores a JSONB dict but nothing populates it — no evaluators, no scoring logic
- `TestResult.transcript` stores a JSONB list but nothing generates it — no execution engine records conversations
- `GraphCompiler` produces structural skeletons with passthrough placeholders — no real agent execution

### 1.2 Root Cause

Layers 1-2 deliver data persistence and domain services for graph, knowledge, and prompt management. By design, they deferred testing execution, evaluation, and generation to Layer 3. The testing models define structure; they lack the services that give them behaviour.

---

## 2. Goals & Non-Goals

### 2.1 Goals

**Primary:**

1. Execute test cases against an agent abstraction — send multi-turn conversations, record transcripts, and persist `TestRun`/`TestResult` records with correct lifecycle status transitions
2. Evaluate agent responses against expected outputs using pluggable evaluators — exact match, substring containment, and semantic similarity — producing normalised scores stored in `TestResult.scores`
3. Generate multi-turn test cases from Jinja2 templates and persona definitions, populating `TestSet`/`TestCase` records
4. Compare test runs to detect regressions — diff scores between runs, flag degradations against configurable thresholds

**Secondary:**

- Establish the `ConversationAgent` protocol to decouple test execution from graph/LLM implementation details
- Establish the `Evaluator` protocol for user-extensible scoring
- Define the canonical turn schema for `TestCase.turns` and `TestResult.transcript`
- Create repositories for `TestCase`, `TestRun`, and `TestResult` to complete the storage layer for all 12 entities

### 2.2 Explicitly Out of Scope

- HTTP API and routes
  - **Reason:** Deferred to Layer 4. Services are consumed programmatically.
- Frontend / Manual Test UI
  - **Reason:** Deferred. Layer 3 builds the backend services that a UI would consume. The web framework decision has not been made.
- Real LLM execution / agent wiring
  - **Reason:** Deferred. The `ConversationAgent` protocol accepts fakes for testing. Real LLM integration requires provider decisions not yet made.
- LLM-as-judge evaluator
  - **Reason:** Requires an LLM provider decision. The `Evaluator` protocol supports adding one later without changes to the runner or scoring infrastructure.
- Concurrent/async test execution
  - **Reason:** The project is synchronous. Sequential execution is sufficient for Layer 3. Concurrency is optimisation, not functionality.
- Authentication and authorisation
  - **Reason:** Deferred to Layer 4. Single-user, local-only scope.

### 2.3 Acceptance Criteria

- Test runner executes all cases in a test set sequentially, producing a `TestRun` with status transitions `pending -> running -> completed` (or `failed` on error)
- Each test case execution produces a `TestResult` with a recorded transcript and evaluator scores
- Multi-turn conversations are driven by the turn schema: the runner sends user turns and collects agent responses
- Exact match evaluator returns 1.0 when response equals expected, 0.0 otherwise
- Contains evaluator returns 1.0 when expected substring is present in response, 0.0 otherwise
- Semantic similarity evaluator returns a float in [0.0, 1.0] based on cosine similarity between response and expected embeddings
- Evaluator protocol allows custom implementations with no changes to the runner
- Test set generator produces `TestCase` records from Jinja2 templates with persona variable substitution
- Persona is a dataclass with name, traits, and style fields used as template variables
- Run comparator computes per-case score diffs between two runs
- Run comparator flags regressions when a score drops below a configurable threshold
- A test run can be marked as baseline; comparisons default to comparing against the baseline
- New repositories (`TestCaseRepository`, `TestRunRepository`, `TestResultRepository`) follow the `BaseRepository` pattern

---

## 3. Proposed Solution

### 3.1 Overview

Layer 3 adds four service classes and three repositories on top of the Layer 1-2 foundation.

The **test runner** (`TestRunner`) orchestrates execution: it iterates through test cases in a test set, drives multi-turn conversations via a pluggable `ConversationAgent` protocol, scores responses with pluggable `Evaluator` instances, and persists results through repositories.

The **evaluator module** defines the `Evaluator` protocol and three concrete implementations: `ExactMatchEvaluator`, `ContainsEvaluator`, and `SemanticSimilarityEvaluator`. Each evaluator scores a single turn (expected vs actual) and returns a float in [0.0, 1.0].

The **test set generator** (`TestSetGenerator`) produces `TestCase` records from Jinja2 templates combined with `Persona` dataclasses. Templates define conversation structures; personas provide variable values.

The **run comparator** (`RunComparator`) diffs two test runs by comparing per-case evaluator scores and flags regressions against configurable thresholds.

All four modules share the established patterns: constructor-injected repository dependencies, domain exceptions, and stateless services.

### 3.2 Key Design Decisions

#### Decision 1: Agent Abstraction — ConversationAgent protocol

**Category:** Architectural
**Choice:** Define a `ConversationAgent` protocol with a single method `send(message: str) -> str`. The test runner calls this protocol, not a compiled graph or LLM directly. A `reset()` method allows clearing conversation state between test cases.
**Rationale:** Decouples test execution from agent implementation. Tests use a fake agent that returns canned responses. Real agent wiring (graph execution with LLM calls) is deferred to Layer 4. The protocol is the only integration point Layer 4 needs to implement.

**Rejected:**

- Direct graph execution: requires LLM provider decisions, wiring node configs to real functions — too much scope for Layer 3
- Callable `(str) -> str` without protocol: no `reset()` hook, no type safety, harder to document

**Plan Handoff:**

- **Affects:** `scripts/core/testing/types.py`
- **Constraint:** Protocol must be runtime-checkable for dependency injection validation
- **Reversibility:** Simple rollback

#### Decision 2: Evaluator Design — Per-turn scoring with float output

**Category:** Architectural
**Choice:** `Evaluator` protocol with `score(expected: str, actual: str) -> float`. Returns a value in [0.0, 1.0]. Multiple evaluators run per turn; results stored as `{"evaluator_name": avg_score}` in `TestResult.scores`.
**Rationale:** Simple, composable interface. Per-turn scoring avoids complex transcript-level evaluation logic. Float output is universally comparable. Multiple evaluators provide multi-dimensional scoring without protocol changes.

**Rejected:**

- Transcript-level evaluation: harder to implement, harder to debug, harder to compare
- Dict output per evaluator: over-engineering — multi-dimensional scoring achieved by running multiple evaluators
- Boolean pass/fail: loses granularity for regression detection

**Plan Handoff:**

- **Affects:** `scripts/core/testing/evaluators.py`, `scripts/core/testing/types.py`
- **Constraint:** Evaluator names must be unique within a runner configuration
- **Reversibility:** Simple rollback

#### Decision 3: Turn Schema — Minimal with per-turn evaluator selection

**Category:** Data Model
**Choice:** `TestCase.turns` follows this schema:
```python
# Each turn in TestCase.turns
{
    "role": "user" | "assistant",
    "content": str,         # User message or expected assistant response
    "evaluators": list[str] # Evaluator names to apply (assistant turns only)
}
```
`TestResult.transcript` follows:
```python
# Each entry in TestResult.transcript
{
    "role": "user" | "assistant",
    "content": str,          # Actual content (user message or agent response)
    "expected": str | None,  # Expected content (assistant turns only)
}
```
**Rationale:** Minimal schema that captures everything needed for execution and evaluation. `evaluators` on assistant turns allows different scoring strategies per turn. Transcript stores both actual and expected for post-hoc analysis.

**Rejected:**

- Rich schema with tool calls and state changes: over-engineering for Layer 3; agents don't execute tools yet
- No evaluator selection per turn: forces same evaluators on all turns, losing flexibility

**Plan Handoff:**

- **Affects:** `scripts/core/testing/types.py` (typed dicts or dataclasses)
- **Constraint:** Schema must be JSON-serialisable for JSONB storage
- **Reversibility:** Simple rollback

#### Decision 4: Test Set Generation — Template-based with Jinja2

**Category:** Integration
**Choice:** Reuse the existing Jinja2 infrastructure. Templates define multi-turn conversation structures with `{{ persona.name }}`, `{{ persona.traits }}` etc. Personas are dataclasses. The generator renders templates, parses the result into turns, and creates `TestCase` records.
**Rationale:** Jinja2 is already a dependency (prompt service). Templates are deterministic and testable. LLM-based generation requires provider decisions not yet made.

**Rejected:**

- LLM-generated test cases: non-deterministic, requires LLM provider, hard to test
- YAML/JSON-only definitions: less expressive than Jinja2 templates with conditionals and loops

**Plan Handoff:**

- **Affects:** `scripts/core/testing/generator.py`
- **Constraint:** Templates must produce valid JSON that parses into the turn schema
- **Reversibility:** Simple rollback

#### Decision 5: Regression Detection — Threshold-based comparison

**Category:** Architectural
**Choice:** `RunComparator` computes per-case, per-evaluator score diffs between two runs. A regression is flagged when `baseline_score - current_score > threshold`. Default threshold: 0.1 (10% drop). Configurable per evaluator.
**Rationale:** Simple, interpretable, and configurable. Statistical approaches (confidence intervals) require multiple runs of the same config — over-engineering for Layer 3.

**Rejected:**

- Statistical regression detection: requires multiple baseline runs, added complexity
- Binary pass/fail comparison: loses score granularity

**Plan Handoff:**

- **Affects:** `scripts/core/testing/comparison.py`, `scripts/core/testing/types.py`
- **Constraint:** Comparison requires both runs to share the same test set
- **Reversibility:** Simple rollback

---

### 3.3 Architecture

**Components:**

| Component | Responsibility | Dependencies |
|-----------|---------------|-------------|
| `TestRunner` | Orchestrates test execution — iterates cases, drives multi-turn conversations via `ConversationAgent`, scores with `Evaluator` instances, persists `TestRun` and `TestResult` records | `TestRunRepository`, `TestResultRepository`, `TestCaseRepository`, `ConversationAgent`, `Evaluator` instances |
| `ConversationAgent` (protocol) | Abstract interface for agent interaction — `send(message) -> response`, `reset()` to clear state | None (implementations wrap compiled graphs or fakes) |
| `Evaluator` (protocol) | Abstract interface for response scoring — `score(expected, actual) -> float` | None (implementations contain scoring logic) |
| `ExactMatchEvaluator` | Returns 1.0 if actual equals expected, 0.0 otherwise | None |
| `ContainsEvaluator` | Returns 1.0 if expected substring found in actual, 0.0 otherwise | None |
| `SemanticSimilarityEvaluator` | Returns cosine similarity between embeddings of expected and actual | `EmbeddingProvider` (from Layer 2) |
| `TestSetGenerator` | Generates `TestCase` records from Jinja2 templates and `Persona` dataclasses | `TestCaseRepository`, `TestSetRepository` (alias for `TestingRepository`), jinja2 |
| `RunComparator` | Compares two test runs — computes score diffs, flags regressions | `TestRunRepository`, `TestResultRepository` |
| `TestCaseRepository` | CRUD for `TestCase` entities | `BaseRepository` |
| `TestRunRepository` | CRUD for `TestRun` entities + status queries | `BaseRepository` |
| `TestResultRepository` | CRUD for `TestResult` entities + bulk create | `BaseRepository` |

**Data Flow — Test Execution:**

1. Caller passes `test_set_id`, `agent_id`, a `ConversationAgent` instance, and a dict of named `Evaluator` instances to `TestRunner.run()`
2. Runner creates a `TestRun` record with `status="pending"`, then updates to `status="running"` with `started_at` timestamp
3. Runner loads all `TestCase` records for the test set
4. For each test case:
   a. Runner calls `agent.reset()` to clear conversation state
   b. Runner iterates through `turns`:
      - For `"user"` turns: calls `agent.send(content)` and records the response
      - For `"assistant"` turns: the previous `send()` response is the actual; the turn's `content` is the expected
   c. Runner applies each evaluator named in the turn's `evaluators` list
   d. Runner computes per-evaluator mean scores across all evaluated turns
   e. Runner creates a `TestResult` record with scores, transcript, and `status="passed"` (or `"failed"` if any evaluator mean is 0.0)
5. Runner updates `TestRun` with `status="completed"` and `completed_at` timestamp
6. On unhandled exception: `status="failed"` with `completed_at`

**Data Flow — Test Generation:**

1. Caller passes a `test_set_id`, a list of `Persona` dataclasses, and a Jinja2 template string to `TestSetGenerator.generate()`
2. Generator renders the template once per persona, substituting persona attributes as variables
3. Each rendered result is parsed as JSON into a list of turns conforming to the turn schema
4. Generator creates a `TestCase` record per persona with the generated turns

**Data Flow — Run Comparison:**

1. Caller passes `baseline_run_id`, `current_run_id`, and an optional `thresholds` dict to `RunComparator.compare()`
2. Comparator loads `TestResult` records for both runs
3. Comparator matches results by `test_case_id`
4. For each matched pair, computes per-evaluator score diffs: `baseline_score - current_score`
5. Flags regressions where diff exceeds the threshold for that evaluator
6. Returns a `ComparisonResult` with per-case diffs and a list of regressions

**Integration Points:**

- Layer 1-2 repositories
  - **Interface:** Constructor-injected repository instances
  - **Contract:** All data access through repository CRUD methods
- Layer 2 `EmbeddingProvider`
  - **Interface:** Injected into `SemanticSimilarityEvaluator` for computing response embeddings
  - **Contract:** Same protocol as Layer 2 — `embed(texts) -> vectors`
- Jinja2
  - **Interface:** Template rendering for test case generation
  - **Contract:** Same as Layer 2 prompt service — `StrictUndefined` mode
- Existing testing models
  - **Interface:** `TestSet`, `TestCase`, `TestRun`, `TestResult` ORM models
  - **Contract:** Unchanged from Layer 1 — all columns and relationships remain as-is

---

### 3.4 Data Model

**New Entities:**

No new database tables. All Layer 3 data fits existing Layer 1 models (`TestSet`, `TestCase`, `TestRun`, `TestResult`).

The following non-persisted types support service logic:

```python
# Turn schema for TestCase.turns
class Turn(TypedDict):
    role: str                # "user" or "assistant"
    content: str             # Message content or expected response
    evaluators: list[str]    # Evaluator names (assistant turns only, optional for user turns)

# Transcript entry for TestResult.transcript
class TranscriptEntry(TypedDict):
    role: str                # "user" or "assistant"
    content: str             # Actual content
    expected: str | None     # Expected (assistant turns only)

# Persona for test generation
@dataclass
class Persona:
    name: str
    traits: list[str]
    style: str

# Comparison types
@dataclass
class CaseComparison:
    test_case_id: UUID
    score_diffs: dict[str, float]    # evaluator_name -> (baseline - current)
    regressions: list[str]           # evaluator names that regressed

@dataclass
class ComparisonResult:
    baseline_run_id: UUID
    current_run_id: UUID
    cases: list[CaseComparison]
    total_regressions: int

# ConversationAgent protocol
@runtime_checkable
class ConversationAgent(Protocol):
    def send(self, message: str) -> str: ...
    def reset(self) -> None: ...

# Evaluator protocol
@runtime_checkable
class Evaluator(Protocol):
    name: str
    def score(self, expected: str, actual: str) -> float: ...
```

**Modified Entities:**

- No schema changes. Existing columns and relationships remain unchanged.
- `TestRun.status` — transitions through `pending -> running -> completed / failed` during execution (column already exists)
- `TestResult.scores` — populated by evaluators as `{"evaluator_name": float}` (column already exists, JSONB)
- `TestResult.transcript` — populated by runner as list of `TranscriptEntry` dicts (column already exists, JSONB)
- `TestResult.status` — set to `"passed"` or `"failed"` based on evaluator scores (column already exists)

**State Requirements:**

- `TestRun` lifecycle is persistent — status transitions stored in database
- `TestResult` scores and transcripts are persistent — written once after case execution
- `Persona` definitions are transient — passed as parameters, not stored
- `ComparisonResult` is transient — computed per call, not persisted
- `ConversationAgent` state is transient — reset between test cases

---

### 3.5 User Experience

N/A — Layer 3 has no user-facing interface. All services are consumed programmatically by later layers.

**User Journey:**

1. N/A — no direct user interaction in this layer

**UI/UX Changes:**

- N/A — no frontend or API in scope

---

### 3.6 Error Handling & Edge Cases

**Error Scenarios:**

| Error Condition | Expected Behaviour | User Experience |
|---|---|---|
| Test set not found | Runner raises `EntityNotFoundError` | N/A — programmatic consumer receives typed exception |
| Test set has zero test cases | Runner creates `TestRun` with `status="completed"`, zero results | N/A — valid empty run |
| Agent `send()` raises an exception | Runner catches, sets `TestResult.status="error"`, records error in transcript, continues to next case | N/A — partial run completion |
| Agent `reset()` raises an exception | Runner sets `TestRun.status="failed"`, stops execution | N/A — caller handles failure |
| Evaluator raises an exception | Runner catches, records `NaN` score for that evaluator, continues | N/A — partial scoring |
| Template rendering fails during generation | Generator raises `jinja2.TemplateError` | N/A — caller handles template error |
| Template output is not valid JSON | Generator raises `ValueError` with descriptive message | N/A — caller fixes template |
| Comparison runs have different test sets | Comparator raises `ValueError` — runs must share the same `test_set_id` | N/A — caller ensures matching runs |
| Comparison finds no matching test cases between runs | Comparator returns `ComparisonResult` with empty `cases` list | N/A — valid empty comparison |
| Baseline run not found | Comparator raises `EntityNotFoundError` | N/A — caller handles missing run |
| Embedding provider fails during semantic evaluation | Evaluator catches, returns 0.0 score | N/A — degraded scoring |

**Edge Cases:**

- Test case with zero turns
  - **Handling:** Runner creates a `TestResult` with empty transcript and empty scores. Status `"passed"` (nothing to fail).
- Test case with only user turns (no assistant turns to evaluate)
  - **Handling:** Runner sends all user turns, records transcript, but no evaluators apply. Scores dict is empty. Status `"passed"`.
- Test case with consecutive user turns
  - **Handling:** Each user turn triggers `agent.send()`. Only assistant turns (which contain expected values) trigger evaluation.
- Evaluator returns value outside [0.0, 1.0]
  - **Handling:** Runner clamps to [0.0, 1.0] before storing.
- Persona with empty traits list
  - **Handling:** Valid. Template receives `persona.traits = []`. Jinja2 loops produce no output.
- Template produces duplicate test case names
  - **Handling:** Accepted. TestCase names are not unique-constrained in the database.
- Comparison where baseline has cases that current run lacks (or vice versa)
  - **Handling:** Only matched cases (by `test_case_id`) are compared. Unmatched cases are excluded.
- Run with all `TestResult.status="error"`
  - **Handling:** `TestRun.status` is still `"completed"` — the run finished, even if individual cases errored.

---

### 3.7 Security & Privacy

**Security Considerations:**

- Jinja2 template injection in test generation
  - **Mitigation:** Same as Layer 2 — prompt/template authors are trusted (single-user, local application). No sandboxing.
- Agent responses stored in `TestResult.transcript`
  - **Mitigation:** Transcripts may contain sensitive content from the agent. Same access controls as other database content.
- Embedding provider for semantic evaluation
  - **Mitigation:** Same as Layer 2 — API keys read from environment variables, never stored or logged.

**Privacy Implications:**

- Test transcripts stored as plain text in JSONB columns
  - **Approach:** Same as Layer 1-2 — data stored as provided. Encryption at rest deferred to infrastructure.

---

### 3.8 Performance Mitigations

**Data Model Efficiency:**

- No new indexes needed. Existing FK indexes on `test_runs.test_set_id`, `test_runs.agent_id`, `test_results.test_run_id`, `test_results.test_case_id` cover all query patterns.

**Query & Data Access Patterns:**

- Test runner loads all test cases for a set in one query via relationship loading
- Test results created individually per case (not batched) — simplifies error handling per case
- Run comparator loads all results for both runs in two queries, then matches in-memory by `test_case_id`
- Semantic similarity evaluator batches `embed()` calls (two texts at a time: expected + actual)

**Caching Strategy:**

- N/A — no caching in Layer 3. Test execution is write-heavy, not read-heavy. Evaluator results are written once and read during comparison.

**Explicitly Not Optimising:**

- Parallel test case execution — sequential is sufficient for single-user scope
- Bulk result creation — per-case creation enables per-case error handling
- Embedding caching in semantic evaluator — premature without usage patterns

---

## 4. Dependencies & Constraints

### 4.1 External Dependencies

- jinja2
  - **Purpose:** Template rendering for test case generation (already a dependency from Layer 2)
- sentence-transformers (via `EmbeddingProvider`)
  - **Purpose:** Semantic similarity evaluator uses the same embedding infrastructure as Layer 2
- All Layer 1-2 dependencies unchanged
  - **Purpose:** ORM, migrations, driver, vector support, tooling

### 4.2 Technical Constraints

- Synchronous execution throughout
  - **Impact:** Test runner processes cases sequentially. No thread pools or async.
- Existing Layer 1 models unchanged — no new columns, no schema changes
  - **Impact:** Services populate existing JSONB columns (`turns`, `scores`, `transcript`) with the defined schemas.
- Constructor-injected dependencies for all services
  - **Impact:** Same pattern as Layers 1-2. Enables test isolation via stub/fake injection.
- `ConversationAgent` and `Evaluator` are protocols, not base classes
  - **Impact:** Any object with the right methods satisfies the protocol. No inheritance required.
- Files <= 500 lines, functions <= 75 lines
  - **Impact:** Each service class in its own file under `scripts/core/testing/`.

### 4.3 Compatibility Requirements

- Layer 1-2 repository interface
  - **Requirement:** New repositories extend `BaseRepository` with the same patterns. Existing repositories used without modification.
  - **Reason:** Layers 1-2 are complete and tested.
- Layer 2 `EmbeddingProvider` protocol
  - **Requirement:** `SemanticSimilarityEvaluator` consumes the same `EmbeddingProvider` from Layer 2.
  - **Reason:** Reuse existing infrastructure; no new embedding abstractions.
- Layer 1 testing models
  - **Requirement:** Services operate on `TestSet`, `TestCase`, `TestRun`, `TestResult` as defined.
  - **Reason:** Schema is stable; services populate existing columns.

---

## 5. Testing Strategy Principles

### 5.1 Testability Requirements

- `TestRunner` accepts `ConversationAgent` and `Evaluator` instances via constructor — tests inject fakes that return canned responses and fixed scores
- Evaluators are pure functions of `(expected, actual)` — no external dependencies except `SemanticSimilarityEvaluator` which accepts an injected `EmbeddingProvider`
- `TestSetGenerator` renders templates to JSON strings — assertions verify parsed output matches expected turn structures
- `RunComparator` operates on in-memory result data — tests create `TestResult` stubs without running real test cases
- All repository interactions are through the same `BaseRepository` interface — stubs follow the established pattern from Layer 2 tests

### 5.2 Test Coverage Areas

**Functional:**

- Test runner creates `TestRun` with correct status transitions (`pending -> running -> completed`)
- Test runner processes multi-turn conversations correctly (user sends, agent responds)
- Test runner applies evaluators to assistant turns and stores scores
- Test runner handles agent errors gracefully (per-case error, not run failure)
- Exact match evaluator scores correctly (1.0 for match, 0.0 for mismatch)
- Contains evaluator scores correctly (1.0 for substring present, 0.0 for absent)
- Semantic similarity evaluator returns cosine similarity in [0.0, 1.0]
- Test set generator produces test cases from templates and personas
- Test set generator handles multiple personas (one test case per persona)
- Run comparator computes correct score diffs between runs
- Run comparator flags regressions exceeding threshold
- Run comparator handles missing/unmatched cases

**Non-Functional:**

- Services handle missing entities with `EntityNotFoundError`
- Runner clamps evaluator scores to [0.0, 1.0]
- Runner continues execution after per-case errors

**Integration:**

- End-to-end: generate test cases -> run against fake agent -> compare two runs -> detect regression

### 5.3 Test Data Requirements

- Fake `ConversationAgent` that returns configurable responses per turn
- Stub evaluators that return fixed scores
- Test case fixtures with various turn structures (single turn, multi-turn, user-only, assistant-only)
- Persona fixtures with varying traits
- Template fixtures that produce valid turn JSON
- Two test runs with overlapping and diverging scores for comparison testing
- Layer 1 test fixtures (Agent, TestSet) reused from existing test infrastructure

---

## 6. Migration

### 6.1 Migration Requirements

N/A — Layer 3 adds service logic on top of existing Layer 1 schema. No schema changes, no data migrations, no feature transitions.

**Data Migration:**

- N/A — no new tables or columns. Existing JSONB columns (`turns`, `scores`, `transcript`) are populated by new service code.

**Feature Migration:**

- N/A — no existing services to replace. Layer 3 introduces new capabilities.

---

## 7. Open Questions

All resolved during brainstorming.

- **Q1:** Should the test runner execute graph compilations directly or use an agent abstraction?
  - **Answer:** Agent abstraction (`ConversationAgent` protocol). Decouples execution from graph internals. Real agent wiring deferred to Layer 4.

- **Q2:** Which evaluator types should Layer 3 include?
  - **Answer:** Exact match, contains, and semantic similarity. LLM-as-judge deferred until LLM provider is decided.

- **Q3:** Should personas be stored in the database?
  - **Answer:** No. Personas are generation parameters (dataclasses), not persistent domain entities. They can be persisted later if needed.

- **Q4:** Should test set generation use LLM or templates?
  - **Answer:** Templates only (Jinja2). LLM generation requires provider decisions not yet made. Templates are deterministic and testable.

- **Q5:** How should regressions be detected?
  - **Answer:** Threshold-based. Configurable per evaluator. Default threshold 0.1 (10% score drop). Statistical approaches deferred.

---

## 8. References

**Related Documents:**

- Layer 2 design: `planning/layer2-agent-execution-design.md`
- Layer 1 design: `planning/layer1-foundation-design.md`
- Project overview: `CLAUDE.md`

**External Resources:**

- Jinja2 documentation — template design
- sentence-transformers documentation — cosine similarity computation

---

## Approval

**Design Review:**

- [ ] Technical feasibility verified
- [ ] Security reviewed
- [ ] Performance mitigations appropriate
- [ ] Testing approach sound
- [ ] Dependencies identified
- [ ] Trade-offs acceptable
- [ ] Open questions resolved or assigned

**Approved by:** _Pending_
**Next step:** Create planning document
