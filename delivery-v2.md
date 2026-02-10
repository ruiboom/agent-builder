# Delivery Orchestrator

## Table of Contents

- [Overview](#1-overview)
- [Iron Laws](#2-iron-laws)
- [Command Rules (MANDATORY)](#3-command-rules-mandatory)
- [Execution Plan](#4-execution-plan)
  - [Phase Sequence](#41-phase-sequence)
- [Phase 1: Red State](#5-phase-1-red-state)
  - [Entry Gate](#51-entry-gate)
  - [Sub-skill Execution](#52-sub-skill-execution)
  - [Exit Gate](#53-exit-gate)
- [Phase 2: Green State](#6-phase-2-green-state)
  - [Entry Gate](#61-entry-gate)
  - [Sub-skill Execution](#62-sub-skill-execution)
  - [Exit Gate](#63-exit-gate)
- [Phase 3: Refactor](#7-phase-3-refactor)
  - [Sub-skill Execution](#71-sub-skill-execution)
  - [Exit Gate](#72-exit-gate)
- [Phase 4: Documentation](#8-phase-4-documentation)
  - [Sub-skill Execution](#81-sub-skill-execution)
  - [Exit Gate](#82-exit-gate)
- [Recovery Protocol](#9-recovery-protocol)
- [Phase Summary](#10-phase-summary)

---

## 1. Overview

This orchestrator coordinates the delivery process through a sequence of sub-skills. Each phase executes in order with human approval gates between phases.

**Inputs:** 
 - Approved delivery plan (`planning/[feature-name]-plan.md`)
 - Approved test manifest (`planning/[feature-name]-tests.md`)

**Invocation:** "Phase [N] - use /agentic-framework/deliver.md with /planning/[feature-name]-plan.md. Run Phase [N]."

**Context:** The delivery plan and test manifest describes WHAT to build. This orchestrator coordinates HOW to execute the plan by invoking specialised sub-skills.

---

## 2. Iron Laws

> **These laws apply to ALL phases and sub-skills.**

1. **No production code without a failing test first**
2. **No phase to be abbreviated or left incomplete**
3. **Every phase MUST end with its Phase Complete Script — no exceptions**
4. **No phase completes without human confirmation**
5. **Phases execute in order — no skipping ahead**

---

## 3. Command Rules (MANDATORY)

**Run commands EXACTLY as shown. No modifications.**

```bash
# Test commands — script handles all flags internally
pytest    # Run all tests
pytest --cov --cov-report=term-missing    # Run tests with coverage report

# Lint
ruff check scripts/ tests/    # Run linter for code quality
ruff check --fix scripts/ tests/    # Auto-fix linting issues

# Typecheck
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


---

## 4. Execution Plan

> **Core principle:** Each phase delegates to a sub-skill. The orchestrator manages sequencing and common rules.
> **Phase Activation:** Human provides Phase # in prompt. If not specified, start at Phase 1.
> **Recovery:** After each sub-skill completes, human begins next Phase in a new conversation.

### 4.1 Phase Sequence

```
Phase 1: Red State         → Sub-skill: delivery-red.md
Phase 2: Green State       → Sub-skill: delivery-green.md
Phase 3: Refactor          → Sub-skill: refactor.md
Phase 4: Documentation     → Sub-skill: documentation.md
Complete: Feature ready for merge
```

**To invoke a phase:** "Phase [N] - use /agentic-framework/deliver.md with /planning/[feature-name]-plan.md. Run Phase [N]."

**Restart protocol:** After completing a phase, human runs "Phase [N+1] - use /agentic-framework/deliver.md with /planning/[feature-name]-plan.md. Run Phase [N+1]." in a new conversation to continue.

---

## 5. Phase 1: Red State

**Goal:** All scenarios from the approved manifest exist as tests and are failing for the correct reasons.

### 5.1 Entry Gate

```
IF Human has not provided Phase # in prompt
  → ASK: "Which phase? Phase 1 (Red), Phase 2 (Green), Phase 3 (Refactor), Phase 4 (Documentation)"
  → WAIT: for human response

IF not read ALL of `/planning/[feature-name]-plan.md`
  → STOP: READ ALL of `/planning/[feature-name]-plan.md` before proceeding.

IF not read ALL of `/planning/[feature-name]-tests.md`
  → STOP: READ ALL of `/planning/[feature-name]-tests.md` before proceeding.

IF test manifest status is not "Approved"
  → STOP: "Cannot proceed. Test manifest not approved."

VALID: Run sub-skill `/agentic-framework/delivery-red.md`
```

### 5.2 Sub-skill Execution

**MANDATORY:** Run the sub-skill `/agentic-framework/delivery-red.md` process exactly.

The sub-skill handles:
- Reading instruction documents
- Test creation checklist
- Running tests and verifying RED state
- Exit gate validation
- Phase Complete Output


### 5.3 Exit Gate

```
IF sub-skill `/agentic-framework/delivery-red.md` not completed
  → STOP: "Phase 1 incomplete. Complete sub-skill before proceeding."

IF sub-skill did not produce "Red Phase Complete Script"
  → GOTO: `/agentic-framework/delivery-red.md` and output "Red Phase Complete Script"


```

---

## 6. Phase 2: Green State

**Goal:** Make all tests pass with minimal production code, whilst adhering to our rules/*.md and instructions/*.md


### 6.1 Entry Gate

````
**Check test status **

```bash
pytest
```

IF not read ALL of `/planning/[feature-name]-tests.md`
  → STOP: READ ALL of `/planning/[feature-name]-tests.md` before proceeding.

COUNT "number of tests" in `/planning/[feature-name]-tests.md`
COUNT "number of failing tests" from unit tests

IF "number of failing tests" < "number of tests" 
  → STOP: "Red Phase incomplete. All tests should be in red state first."
  → ASK: human how to proceed.

VALID: Run sub-skill `/agentic-framework/delivery-green.md`
````

### 6.2 Sub-skill Execution

**MANDATORY:** Run the sub-skill `/agentic-framework/delivery-green.md` process exactly.

The sub-skill handles:
- Reading instruction documents
- Implementation process
- Running tests and verifying GREEN state
- Lint and typecheck validation
- Coverage validation
- Exit gate validation
- Phase Complete Output

**Do not duplicate sub-skill logic in the orchestrator.**

### 6.3 Exit Gate

````
**Check test status **

```bash
pytest
```

IF ANY FAILING TESTS 
  → STOP: "Green Phase is incomplete. Complete Phase 2 before proceeding."

IF sub-skill did not produce "Green Phase Complete Script"
  → GOTO: `/agentic-framework/delivery-green.md` and output "Green Phase Complete Script"

````

---

## 7. Phase 3: Refactor

**Goal:** Improve code structure and quality while keeping all tests green.

### 7.1 Sub-skill Execution

**MANDATORY:** Run the sub-skill `/agentic-framework/refactor.md` process exactly.

The sub-skill handles:
- Metrics discovery
- Refactoring opportunities identification
- Human approval for refactoring decisions
- Refactoring execution
- Exit gate validation
- Phase Complete Output (or Skipped Output)

**Do not duplicate sub-skill logic in the orchestrator.**

### 7.2 Exit Gate

```
IF ANY unit test errors
IF ANY linting errors or warnings
IF ANY type checking errors or warnings
  → STOP: "Refactor is incomplete. Complete Refactor before proceeding."

IF sub-skill did not produce "Refactor Complete Script"
  → GOTO: `/agentic-framework/refactor.md` and output "Refactor Complete Script"

```

---

## 8. Phase 4: Documentation

**Goal:** Document the work and mark feature complete.

### 8.1 Sub-skill Execution

**MANDATORY:** Run the sub-skill `/agentic-framework/documentation.md` process exactly.

The sub-skill handles:
- Reading writing rules
- Instruction document updates
- Planning document updates
- Doc comments validation
- README updates
- Exit gate validation
- Phase Complete Output

**Do not duplicate sub-skill logic in the orchestrator.**

### 8.2 Exit Gate

```
IF sub-skill `/agentic-framework/documentation.md` not completed
  → STOP: "Phase 4 incomplete. Complete sub-skill before proceeding."

IF sub-skill did not produce Documentation Complete Script
  → GOTO: `/agentic-framework/documentation.md` and output "Documentation Complete Script"

```

---

## 9. Recovery Protocol

**When a phase fails:**

1. Orchestrator identifies failure point
2. Sub-skill guides human to fix issue
3. Sub-skill completes with success message
4. Human runs delivery again in a **new conversation** starting at current phase
5. Example: "Run Phase 2 - `/agentic-framework/delivery.md` for `/planning/[featureName]-plan.md"

**Why new conversation:**
- Avoids context problems with compact/summarisation
- Framework provides full understanding at each conversation start
- Clear progress tracking

**Progress tracking:**
- Each phase output shows what passed
- Human knows exactly where to resume
- No ambiguity about state

---

## 10. Phase Summary

| Phase | Name          | Sub-skill              | Human        | Commit      |
| ----- | ------------- | ---------------------- | ------------ | ----------- |
| 1     | Red State     | delivery-red.md        | **Review**   | `test:`     |
| 2     | Green State   | delivery-green.md      | **Review**   | `feat:`     |
| 3     | Refactor      | refactor.md            | **Decision** | `refactor:` |
| 4     | Documentation | documentation.md       | **Sign-off** | `docs:`     |

**Human involvement at every phase exit is mandatory.** No phase completes without human confirmation.

**Invocation:** "Phase [N] - use /agentic-framework/deliver.md with /planning/[feature-name]-plan.md. Run Phase [N]."

---

---
**END OF DOCUMENT:** Total sections: 10 | Purpose: Delivery orchestrator with phase coordination