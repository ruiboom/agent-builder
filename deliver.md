# Delivery Process

## 1. Overview

This skill defines the 4-phase delivery process for executing any approved tests. All phases execute in order with human approval gates.

**Input:** Approved test document (`planning/[feature-name]-tests.md`)

**Invocation:** "Run Phase [N]" or "Execute Phase [N]: [Name]"

**Context:** The plan document describes WHAT to build. This skill describes HOW to execute any plan.

---

## Table of Contents

- [Overview](#1-overview)
- [Execution Plan](#2-execution-plan)
- [Command Rules (MANDATORY)](#3-command-rules-mandatory)
- [Phase 1: Red State](#4-phase-1-red-state)
  - [Entry Gate](#41-phase-1---entry-gate)
  - [Checklist](#42-checklist)
  - [Exit Gate](#43-phase-1---exit-gate)
  - [Phase 1 Complete Output](#44-phase-1-complete-output)
- [Phase 2: Green State](#5-phase-2-green-state)
  - [Entry Gate](#51-entry-gate)
  - [Process](#52-process)
  - [Checklist](#53-checklist)
  - [Exit Gate](#54-exit-gate)
  - [Phase 2 Complete Output](#55-phase-2-complete-output)
- [Phase 3: Refactor](#6-phase-3-refactor)
  - [Entry Gate](#61-entry-gate)
  - [Process](#62-process)
  - [Exit Gate](#63-exit-gate)
  - [Phase 3 Skipped Output](#64-phase-3-skipped-output)
- [Phase 4: Documentation](#7-phase-4-documentation)
  - [Entry Gates](#71-entry-gates)
  - [Checklist](#72-checklist)
  - [Exit Gate](#74-exit-gate)
  - [Phase Complete Output](#74-phase-complete-output)
- [Phase Summary](#phase-summary)

---

## 2. Execution Plan

> **Iron law:** No production code without a failing test first.
> **Iron law:** No phase to be abbreviated or left incomplete.
> **Iron law:** Every phase MUST end with its Phase Complete Output — no exceptions.
> **Human law:** No phase completes without human confirmation.
> Phases execute in order. Each phase has an entry gate, exit gate, and human checkpoint.

```
Phase 1: Red State         → Human review required
Phase 2: Green State       → Human review required
Phase 3: Refactor          → Human decision required
Phase 4: Documentation     → Human sign-off required
```

**To invoke a phase:** "Run Phase [N]" or "Execute Phase [N]: [Name]"



**Quality tools (cached by default):**

- `ruff check scripts/ tests/` — Linting
- `mypy scripts/ tests/` — Type check
---

## 3. Command Rules (MANDATORY)

**Run commands EXACTLY as shown. No modifications.**

```bash
# Test Tooling
pytest    # Run all tests
pytest --cov --cov-report=term-missing    # Run tests with coverage report

# Linting
ruff check scripts/ tests/    # Run linter for code quality
ruff check --fix scripts/ tests/    # Auto-fix linting issues

# Type Check 
mypy scripts/ tests/    # Run type checker
```

**NEVER add:**

- `--testPathPattern=` — script converts positional args automatically
- `--no-coverage` — script handles coverage settings
- `2>&1` — shell captures both streams
- `| tail`, `| head`, `| grep` — breaks auto-approval, output already logged

```bash
# WRONG — will require manual approval
pytest -- --testPathPattern="file.test.ts" 2>&1 | head -100

# RIGHT — auto-approved
pytest file.test.ts
```

**Check test status**

```bash
pytest
```


---

## 4. Phase 1: Red State

**Goal:** All scenarios from the approved manifest exist as tests and are failing for the correct reasons.

### 4.1 Phase 1 - Entry Gate

```
IF not read ALL of `/planning/[feature-name]-tests.md`
  → READ ALL of `/planning/[feature-name]-tests.md` before proceeding

IF test manifest status is not "Approved"
  → STOP. "Cannot proceed. Test manifest not approved."

READ ALL of the Repo Structure documents:
  →  `/agentic-framework/instructions/purpose.md` # Provides an overview of the goal and capabilities of the service
  →  `/agentic-framework/instructions/architecture.md` # Services architectural structure and design principles
  →  `/agentic-framework/instructions/error-handling.md` # Error handling patterns and conventions for the repository

READ ALL of the Original plan to understand "delivery scope":
  - `/planning/[feature-name]-design.md` # Original design document


VALID: Continue with Phase 1.
```

### 4.2 Checklist

- [ ] Create all test files listed in `[feature-name]-tests.md`
- [ ] For each scenario:
  - [ ] Add a clearly named test case in the correct test file
  - [ ] Ensure the test describes behaviour in plain English
  - [ ] Sufficient scaffolding exists in `src/` to compile (empty classes, interfaces, functions)
  - [ ] No production code implements the desired behaviour
  - [ ] Avoid asserting on mocks or test-only behaviour
- [ ] Run each new test file and **verify RED**:
  - [ ] Test fails (not errors)
  - [ ] Failure reason matches "behaviour not implemented yet"
  - [ ] No placeholder assertions (`expect(true).toBe(false)` or similar literals)
  - [ ] If test passes immediately → fix the test
- [ ] Verify scaffolding contains no placeholder comments implying incomplete work:
  - [ ] No `// Additional ... as defined in ...`
  - [ ] No `// TODO: add remaining ...`
  - [ ] No `// See ... for full definition`
  - [ ] Every interface/type is complete or explicitly empty
- [ ] Update progress markers in `[feature-name]-tests.md`

**Commands (use targeted runs only — never run full suite in this phase):**

```bash
pytest module.test.ts   # Run specific unit test file
mypy scripts/ tests/                  # Verify scaffolding compiles```

**Why typecheck in Phase 1?** Scaffolding (empty functions, interfaces, types) must compile for tests to fail correctly rather than error. Catch type issues early before implementation begins.

### 4.3 Phase 1 - Exit Gate

**PROHIBITED: Self-approving Phase 1 when any new test passes or errors instead of failing.**

**Run once before human review:**

```bash
pytest                       # Verify all tests fail correctly
mypy scripts/ tests/                  # Scaffolding must compile```

**Verify  expected failures:**

**Check test status**

```bash
pytest
```


```
IF any scenario in test manifest lacks a corresponding test
  → STOP. "Missing tests for: [list scenarios]"

IF any new test passes immediately
  → STOP. "Test passes without implementation - invalid test: [test name]"
  → Fix the test to assert real behaviour. No placeholder assertions.

IF any new test errors instead of fails
  → STOP. "Test errors, not fails - fix compilation: [test name]"

IF any test uses placeholder assertion (expect(true).toBe(false) or similar)
  → STOP. "Placeholder assertion - test fails for wrong reason. Rewrite to assert on expected behaviour."

IF scaffolding contains comments implying incomplete implementation
  → STOP. "Placeholder comment found. Complete the definition or remove it. No '// Additional columns...', '// TODO: add remaining...', '// See X for full definition'."

IF `mypy scripts/ tests/` has errors
  → STOP. "Scaffolding has type errors. Fix before proceeding."
IF log does not show expected number of failures
  → STOP. "Expected [N] failing tests, log shows different count."
  → Every new test must fail. Count must match test manifest.

VALID: Show "§4.4 Phase 1 Complete Output"

---

Criteria for VALID (ALL required):
- Every scenario has a corresponding test
- Every new test fails (not errors, not passes)
- New test count matches manifest count
- No test contains `expect(true).toBe(false)` (or similar)
- Every failure reason is "behaviour not implemented"
- Scaffolding compiles (typecheck passes = 0 errors)
- Log confirms expected failure count
- Documents updated

If criteria fail → fix the tests. Phase 1 MUST not complete with passing or erroring tests.
```

### 4.4 Phase 1 Complete Output

**PREREQUISITE:** Exit Gate must pass (all new tests fail correctly, typecheck clean, counts match).

**PROHIBITED:** Producing this output when tests pass or error instead of failing.

**MANDATORY:** After Exit Gate passes, produce this output EXACTLY. Do not skip or paraphrase.

```
---
                           PHASE 1 COMPLETE: RED STATE

---

Test files created:
- `tests/path/to/file.test.ts` ([N] tests)
- `tests/path/to/other.test.tsx` ([N] tests)

[N] tests failing correctly. Typecheck passed.

Sample failures:
1. "[failure message]"
2. "[failure message]"
3. "[failure message]"

Commit

test: [feature name]

[2 lines describing (1) primary test coverage, (2) secondary focus or edge cases]

---
Review tests and commit. Start new conversation with:

Phase 2 - use /agentic-framework/deliver.md with /planning/[feature-name]-plan.md. Run Phase 2.

---
```

---

## 5. Phase 2: Green State

**Goal:** Make all tests pass with minimal production code. No refactoring in this phase.

### 5.1 Entry Gate

**Verify RED state:**

**Check test status**

```bash
pytest
```


```
IF Phase 1 exit gate not passed
  → STOP. "Phase 1 incomplete. Not all tests are in red state."

IF any test from manifest is missing
  → STOP. "Missing tests. Return to Phase 1."

IF log shows "0 failed" or no failures
  → STOP. "Tests not in red state. Return to Phase 1."

READ Repo Structure documents:
  →  `/agentic-framework/instructions/purpose.md` # Provides an overview of the goal and capabilities of the service
  →  `/agentic-framework/instructions/architecture.md` # Services architectural structure and design principles
  →  `/agentic-framework/instructions/error-handling.md` # Error handling patterns and conventions for the repository

READ Original plan to understand "delivery scope":
  - `/planning/[feature-name]-design.md` # Original design document


VALID: Continue with Phase 2.
```

### 5.2 Process

**IRON LAW: Phase 2 completes when failures = 0. No exceptions.**

For each failing test:

1. **Write minimal implementation** — Smallest code to pass the test
2. **Verify GREEN** — Run `pytest <test-file>`
3. **Move to next test** — Do not refactor yet

**If you cannot make a test pass after 3 attempts:**
- Stop working on implementation
- Ask question to escalate to human
- Provide test name, failure reason, attempts made, recommendation
- Wait for human decision

**Do NOT:**

- Rationalise failures as "acceptable", "follow-up work", or "integration only"
- Skip failing tests without human approval
- Complete Phase 2 with failures > 0 for any reason
- Add behaviour beyond what the test requires
- Refactor (that's Phase 3)
- Optimise prematurely
- Add "nice to have" code
- Run full test suite or coverage until exit gate

**Commands (during implementation):**

```bash
pytest    # Run all tests
pytest --cov --cov-report=term-missing    # Run tests with coverage report

ruff check scripts/ tests/    # Run linter for code quality
ruff check --fix scripts/ tests/    # Auto-fix linting issues

ruff check scripts/ tests/    # Run linter for code quality
ruff check --fix scripts/ tests/    # Auto-fix linting issues
```

**Must lint/typecheck during Phase 2** Catch issues while context is fresh.

### 5.3 Checklist

- [ ] All tests from `[feature-name]-tests.md` passing
- [ ] No production methods exist without test coverage
- [ ] No "test-only" methods in production code
- [ ] No placeholder comments implying incomplete implementation:
  - [ ] No `// Additional ... as defined in ...`
  - [ ] No `// TODO: add remaining ...`
  - [ ] No `// See ... for full definition`
  - [ ] All interfaces/types fully defined with real properties
- [ ] `ruff check scripts/ tests/` exits with zero errors and zero warnings
- [ ] `mypy scripts/ tests/` exits with zero errors- [ ] No file has < 80% coverage (low coverage = code added outside test manifest)

**Exit gate commands (run ONCE before human review):**

```bash
pytest                # Full suite — verify all green (updates log)
ruff check scripts/ tests/                # All linting - verify no warnings or errors
mypy scripts/ tests/          # Type check - verify no warnings or errors ```

**Verify Green State:**
**Check test status**

```bash
pytest
```


Coverage thresholds (enforced at exit gate only): 90%

### 5.4 Exit Gate

**PROHIBITED: Self-approving failed tests or rationalising failures.**

```
IF `pytest` shows failures > 0
  → STOP. "Tests failing: [count]. Fix implementation."
  → Fix the failing tests. No exceptions for "integration tests" or "follow-up work".

IF log shows failures > 0
  → STOP. "Log shows failures. All tests must pass."

IF you cannot fix a failing test after 3 implementation attempts
  → ESCALATE TO HUMAN:
    • Test name and file path
    • Expected behaviour
    • Current failure message
    • Implementation attempts (list 3 approaches tried)
    • Recommendation (skip test / modify test / change approach)
  → Human decides. You must not skip tests without approval.


IF `ruff check scripts/ tests/` has errors or warnings
  → STOP. "Lint issues: [count]. Fix before proceeding."

IF `mypy scripts/ tests/` has errors
  → STOP. "Type errors: [count]. Fix before proceeding."
IF Coverage fails thresholds
  → STOP. "Coverage below threshold. Add tests or implementation."
  → Required: ≥ 90%,
  → 89% is not 90%. Meet the threshold.

IF any file has low coverage (< 80% lines or branches)
  → STOP. "VIOLATION: Low coverage file detected."
  → Low coverage after green tests indicates code added without test manifest coverage.
  → DESCRIBE to human:
    • File path and coverage percentage
    • Uncovered lines/functions (from coverage report)
    • What the uncovered code does
  → ASK human: "This code is not covered by the test manifest. Options:
    [A] Add tests for this code (update test manifest first)
    [B] Remove the uncovered code (out of scope)
    [C] Accept as-is with justification"
  → Wait for human decision before proceeding.

IF `black scripts/ tests/` not run
  → STOP. "Code not formatted. Run `black scripts/ tests/` to auto-fix."

IF code contains placeholder comments
  → STOP. "Incomplete code. No '// Additional columns...', '// TODO: add remaining...', '// See X for full definition'. Complete or remove."

VALID: Output "§5.5 Phase 2 Complete Output"

---

Criteria for VALID (ALL required):
- Failures = 0 (log confirms 100% passing)
- Lint errors = 0, warnings = 0
- Type errors = 0- Test coverage ≥ 90%
- No file with < 80% coverage (indicates code outside test manifest)
- Format clean (if format_check exists)

If criteria fail → fix issues or escalate to human. Phase 2 CAN NEVER complete with red tests.
```

### 5.5 Phase 2 Complete Output

**PREREQUISITE:** Exit Gate must pass (failures = 0, coverage ≥ thresholds, lint clean, types clean).

**PROHIBITED:** Producing this output when Exit Gate criteria fail.

**MANDATORY:** After Exit Gate passes, produce this output EXACTLY. Do not skip or paraphrase.

```
---
                         PHASE 2 COMPLETE: GREEN STATE

---

Files created:
- `src/path/to/file.ts`
- `src/components/layer/Component/index.tsx`

Files modified:
- `src/path/to/existing.ts`

[N] tests passing. Coverage: [X]% lines, [Y]% functions, [Z]% branches.

Commit

feat: [feature name]

[2 lines describing (1) primary capability, (2) key technical approach]

---
Review implementation and commit. Start new conversation with:

Phase 3 - use /agentic-framework/deliver.md with /planning/[feature-name]-plan.md. Run Phase 3.

---
```

---

## 6. Phase 3: Refactor

**Goal:** Improve code structure and quality while keeping all tests green.

### 6.1 Entry Gate

**Verify Green state:**
**Check test status**

```bash
pytest
```


```
IF tests not green
  → STOP. "Phase 2 incomplete. Tests must be green before refactoring."

IF `/agentic-framework/refactor.md` has not been read this session
  → STOP. Read refactoring skill before proceeding.

VALID: Continue with Phase 3.
```

### 6.2 Process

**MANDATORY:** Run the sub-skill `/agentic-framework/refactor.md` process exactly. 

 All refactoring steps, metrics discovery, reporting, human approval, and execution are defined in that skill.

**Do not deviate from the refactor.md workflow.**

### 6.3 Exit Gate

IF `/agentic-framework/refactor.md process` was not followed
→ STOP. RESTART PROCESS. "Phase 3 requires strict adherence to refactor.md skill."

IF human selected option [D] (skip refactoring) in refactor.md
→ VALID. Log justification. Output "§6.4 Phase 3 Skipped Output".

### 6.4 Phase 3 Skipped Output

**MANDATORY:** After Exit Gate passes, produce this output EXACTLY. Do not skip or paraphrase.

```
---
                          PHASE 4 REFACTOR SKIPPED

---

Changes made:
- [Specific refactor: extraction, split, rename]
- [Specific refactor: complexity reduction]
- [Specific refactor: duplication removal]

Tests still green. Lint/typecheck clean.

Commit

refactor: [feature name]

[3 lines describing (1) primary structural change, (2) secondary improvement, (3) metric improvement]

---
Review refactors and commit. Start new conversation with:

Phase 4 - use /agentic-framework/deliver.md with /planning/[feature-name]-plan.md. Run Phase 4.
---
```

---

## 7. Phase 4: Documentation

**Goal:** Document the work and mark feature complete.

### 7.1 Entry Gates

**Verify Green state:**
**Check test status**

```bash
pytest
```


```
IF Phase 3 exit gate not passed
  → STOP. "Phase 3 incomplete. Complete or skip refactoring first."
IF Unit Tests shows ANY failures
  → STOP. "Tests not green. Return to Phase 3."

IF  not read `/agentic-framework/rules/writing.md`
  → INVALID: STOP - Read `/agentic-framework/rules/writing.md` before proceeding

VALID: GOTO `§7.2 Checklist`
```

### 7.2 Checklist

#### Instruction Document Update Criteria

Update `/agentic-framework/instructions/*.md` documents when implementation introduces **reusable patterns** or **structural decisions** that future agents must follow.

**MUST NOT update `/agentic-framework/instructions/*.md` for:**
- Feature-specific implementation details (those belong in design docs)
- One-off solutions or isolated fixes
- Obvious or standard patterns already implied
- Minor variations on existing documented patterns

**MUST update `/agentic-framework/instructions/*.md` when:**
- A new architectural boundary or layer is established
- A new pattern becomes the standard approach for the repo
- Existing documented patterns are superseded or contradicted
- Core structural assumptions change
- New error handling strategy emerges as best practice
- Database schema or access patterns are established
- UI component patterns or composition approaches are formalised

#### `planning/[featureName]-*.md` Documentation Update Rules

Update `/planning/[featureName]-design.md` when implementation revealed:
- Changes to design intent or architectural decisions
- Different component structure or patterns than planned
- New trade-offs or constraints discovered
- Deviations from original design approach
- Context for future work

Always update **design doc** Status with "Completed".

Update `/planning/[featureName]-plan.md` when implementation involved:
- Different file paths or modifications than specified
- Adjusted test strategy specifics
- Added/changed dependencies or versions
- Modified execution details

Always update **plan doc** Status with "Completed".


#### Doc Comments

Check all new or changed functions and pages and ensure that they have full doc-comments

IF ANY public functions and pages do not have doc-comments
  → INVALID: STOP - ALL public functions and pages should have doc-comments
  → ADD doc-comments to all public functions and pages


#### Update Checklist
- [ ] Design document updated (`/planning/[featureName]-design.md`):
  - [ ] Implementation decisions and rationale captured
  - [ ] Deviations from original design documented with reasons
  - [ ] New patterns or approaches introduced during development
  - [ ] Known limitations or trade-offs discovered
  - [ ] Context for future work preserved
  - [ ] Status "Completed"
- [ ] Plan document updated (`/planning/[featureName]-plan.md`):
  - [ ] Implementation changes documented
  - [ ] Actual vs planned file modifications noted
  - [ ] Test strategy adjustments recorded
  - [ ] Dependency changes listed
  - [ ] Status "Completed"
- [ ] Instruction documents updated (only if implementation introduced significant reusable patterns):
  - [ ] `/agentic-framework/instructions/architecture.md` # Services architectural structure and design principles — Update if implementation added:
    - [ ] New architectural layers or module boundaries
    - [ ] New service patterns or component organization approaches
    - [ ] Significant structural patterns agents must follow
    - [ ] Changes to dependency rules or communication patterns
    - [ ] New code organization conventions
  - [ ] `/agentic-framework/instructions/error-handling.md` # Error handling patterns and conventions for the repository — Update if implementation added:
    - [ ] New error types or error classification
    - [ ] New error handling patterns or strategies
    - [ ] New error boundary implementations
    - [ ] Changes to error reporting, logging, or testing approaches
  - [ ] `/agentic-framework/instructions/purpose.md` # Provides an overview of the goal and capabilities of the service — Update if implementation:
    - [ ] Added new major capabilities that redefine repo scope
    - [ ] Changed core functionality or system boundaries
    - [ ] Modified primary use cases or system identity
- [ ] Doc comments added in plain UK English (following `/agentic-framework/rules/writing.md`):

```typescript
"requiredToBeDocumented": [
    "Class",
    "Enum",
    "Function",
    "Interface",
    "TypeAlias",
    "Variable"
  ],
  "excludePrivate": true,
  "excludeProtected": true,
  "excludeExternals": true,
  "excludeInternal": true,
  "disableSources": true
```
- [ ] Updated `README.md` with:
  - Important new behaviour (keep high-level and user-focused)
  - Usage examples
  - Configuration or environment variables
- [ ] Updated plan document:
  - [ ] Set **Status** to `✅ Completed`
  - [ ] Summary of what was implemented in Progress section
- [ ] Updated test manifest:
  - [ ] Set **Status** to `✅ Completed`
  - [ ] All progress markers show "Completed ✅"
- [ ] Page integration verified (if new page created):
  - [ ] All 6 gates in `/agentic-framework/instructions/new-page.md` pass


### 7.4 Exit Gate

```
IF design document (`/planning/*-design.md`) not updated with implementation context
  → STOP. "Design document must capture implementation decisions, deviations, and context for future work."

IF implementation introduced new architectural patterns/layers not documented in architecture.md
  → STOP. "Update `/agentic-framework/instructions/architecture.md` # Services architectural structure and design principles with new structural patterns that agents must follow."

IF implementation introduced new error handling patterns not documented in error-handling.md
  → STOP. "Update `/agentic-framework/instructions/error-handling.md` # Error handling patterns and conventions for the repository with new error approach or classification."

IF implementation changed core functionality requiring purpose.md update
  → STOP. "Update `/agentic-framework/instructions/purpose.md` # Provides an overview of the goal and capabilities of the service with capability or boundary changes."


IF plan document status is not "✅ Completed"
  → STOP. "Update plan status."

IF test manifest status is not "✅ Completed"
  → STOP. "Update test manifest status."

VALID: Output  "§7.4 Phase Complete Output"
```

### 7.4 Phase Complete Output

**MANDATORY:** After Exit Gate passes, produce this output EXACTLY. Do not skip or paraphrase.

```
---
                       PHASE 4 COMPLETE: DOCUMENTATION

---

Feature summary: [what was built]

Files created: [list]
Files modified: [list]

Test count: [N] tests across [M] files
Coverage: [X]% lines, [Y]% functions, [Z]% branches

Documentation:
- Doc comments for [N] exports
- README updated with [section]
- Design doc updated with implementation context
- Instruction docs updated: [list which ones, or "none (no new patterns)"]

Status updated:
- `planning/[feature-name]-plan.md` → ✅ Completed
- `planning/[feature-name]-tests.md` → ✅ Completed

Commit

docs: [feature name]

[3 lines describing (1) documentation added, (2) design doc updates, (3) "Feature complete."]

---
Review documentation and commit.

Before merge, consider running:
- /agentic-framework/review-code.md for final code review
- /agentic-framework/review-tests.md for test quality check
- /agentic-framework/review-architecture.md for overall structure check

FEATURE COMPLETE ✅

---
```

---

## Phase Summary

| Phase | Name          | Entry Verification | Tests                        | Lint/Typecheck                         | Human        | Commit      |
| ----- | ------------- | ------------------ | ---------------------------- | -------------------------------------- | ------------ | ----------- |
| 1     | Red State     | Manifest approved  |  | Typecheck only (scaffolding)           | **Review**   | `test:`     |
| 2     | Green State   | Log: failures      | Full + coverage              | Cached during; full at exit            | **Review**   | `feat:`     |
| 3     | Refactor      | Log: green         | Full (no coverage)           | **First step** (metrics); full at exit | **Decision** | `refactor:` |
| 4     | Documentation | Log: green         | Full (final)                 | Full at exit                           | **Sign-off** | `docs:`     |

**Human involvement at every phase exit is mandatory.** No phase completes without human confirmation.

**Invocation:** "Do Phase [N] or [Name]" or "Run Phase [N] or [Name]"

---

---
**END OF DOCUMENT:** Total sections: 8 | Purpose: Execute TDD delivery phases for approved tests
