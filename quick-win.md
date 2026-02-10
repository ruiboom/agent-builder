# Quick Wins: Post-Delivery Refinement

## Overview

Refine already-delivered features when delivery doesn't quite meet expectations or small tweaks would provide quick wins. Iterate on existing work with documented context.

**Goal:** Make targeted refinements to delivered features while maintaining design continuity and test coverage.

**NOT for:**

- New features → use [brainstorming.md](brainstorming.md)
- Bug fixes with clear symptoms → use [bugs.md](bugs.md)
- Code quality improvements → use [refactor.md](refactor.md)
- Unknown problems or uncertainty → use [investigate.md](investigate.md)

**Outputs:**

- Updated design document with refinement context
- TypeDoc comments for changed code
- Tests following TDD principles

---

## Table of Contents

- [Overview](#overview)
- [The Process](#the-process)
  - [Non-Negotiable Rules](#non-negotiable-rules)
  - [Entry Gate](#entry-gate)
- [Phase 1: Locate Design Context](#phase-1-locate-design-context)
  - [Agent Actions (Silent)](#11-agent-actions-silent)
  - [Present Design Context](#12-present-design-context)
- [Phase 2: Define Refinement](#phase-2-define-refinement)
  - [Required Questions](#21-required-questions)
  - [Present Refinement Definition](#22-present-refinement-definition)
- [Phase 3: Verify Test Suite](#phase-3-verify-test-suite)
  - [Run Existing Tests](#31-run-existing-tests)
  - [Present Test State](#32-present-test-state)
- [Phase 4: Gather Context](#phase-4-gather-context)
  - [Required Reading](#41-required-reading)
  - [Confirm Standards Loaded](#42-confirm-standards-loaded)
- [Phase 5: RED — Write Failing Tests](#phase-5-red--write-failing-tests)
  - [Write Minimal Test](#51-write-minimal-test)
  - [Verify RED State](#52-verify-red-state)
- [Phase 6: GREEN — Minimal Implementation](#phase-6-green--minimal-implementation)
  - [Implement Refinement](#61-implement-refinement)
  - [Verify GREEN State](#62-verify-green-state)
- [Phase 7: REFACTOR (If Needed)](#phase-7-refactor-if-needed)
  - [Assess Need](#71-assess-need)
  - [Refactor and Verify](#72-refactor-and-verify)
- [Phase 8: Update Documentation](#phase-8-update-documentation)
  - [Update Design Document](#81-update-design-document)
  - [Add Doc-Comments](#82-add-doc-comments)
  - [Verify Documentation](#83-verify-documentation)
  - [Present Documentation Updates](#84-present-documentation-updates)
- [Phase 9: Final Verification](#phase-9-final-verification)
  - [Run Full Check](#91-run-full-check)
  - [Verify Checklist](#92-verify-checklist)
- [Quick-Win Complete](#quick-win-complete)
- [Anti-Patterns](#anti-patterns)
- [Common Rationalisations](#common-rationalisations-forbidden)
- [Final Rule](#final-rule)

---

## The Process

### Non-Negotiable Rules

<CRITICAL_REQUIREMENT type="MANDATORY">

- You MUST locate and read the original design document before proceeding
- You MUST verify work is small enough (≤3 files, ≤3 acceptance criteria)
- You MUST read all relevant testing standards before writing any tests
- You MUST follow TDD principles: RED → GREEN → REFACTOR
- You MUST update the original design document with refinement context
- You MUST add Doc-comments for any changed code
- You MUST verify tests are green before and after implementation
- You MUST read and follow `/agentic-framework/rules/writing.md`
- You MUST use UK English spelling throughout
- You MUST NOT proceed if scope exceeds quick-win thresholds

</CRITICAL_REQUIREMENT>

---

### ENTRY GATE

```
IF original design document does not exist
  → INVALID: REDIRECT to `/agentic-framework/brainstorming.md` — No design doc means no delivered feature

IF work affects 4+ files
  → INVALID: REDIRECT to `/agentic-framework/brainstorming.md` — Too large for quick-win

IF work introduces new architectural patterns
  → INVALID: REDIRECT to `/agentic-framework/brainstorming.md` — New patterns require full workflow

IF work has 4+ acceptance criteria
  → INVALID: REDIRECT to `/agentic-framework/brainstorming.md` — Too complex for quick-win

IF work is small refinement (≤3 files, ≤3 acceptance criteria, tweaks existing delivered feature)
  → VALID: Continue to Phase 1
```

---

## Phase 1: Locate Design Context

**Do not start refining.** Find and understand the original design first.

### 1.1 Agent Actions (Silent)

```
SEARCH for design document:
  - Check `planning/` for `*-design.md` matching the feature
  - Check `planning/archive/*` for archived design documents
  - If multiple found, most recent takes precedence

READ design document completely:
  - Original acceptance criteria
  - Key decisions and trade-offs
  - Implementation approach
  - Any previous refinements

```

### 1.2 Present Design Context

**Output to human:**

```
Design Context:

Design document: `planning/[path]/[feature]-design.md`

Original feature: [Feature name and purpose]

Key decisions from design:
- [Decision 1]: [Rationale]
- [Decision 2]: [Rationale]

Original acceptance criteria:
- [Criterion 1]
- [Criterion 2]

Previous refinements (if any):
- [Date]: [What was refined]

Current implementation files:
- `src/path/to/file.ts`
- `src/path/to/other.ts`

Does this match your understanding of the feature?
```

**Wait for validation**

**If design document not found:** Ask human for location. DO NOT PROCEED until design document is located.

---

## Phase 2: Define Refinement

**Ask one question at a time.** Prefer multiple choice.

### 2.1 Required Questions

Ask these questions sequentially (one at a time):

**Question 1 — Current Behaviour:**

```
What is happening now that doesn't meet expectations?

A) [Inferred behaviour from code review]
B) [Alternative possibility]
C) Something else (please describe)
```

**Wait for answer**

**Question 2 — Desired Behaviour:**

```
What should happen instead?

A) [Inferred desired state]
B) [Alternative desired state]
C) Something else (please describe)
```

**Wait for answer**

**Question 3 — Scope Confirmation:**

```
This refinement will affect:

Files: [List 1-3 files]
Acceptance criteria: [List 1-3 criteria]

Is this scope correct?
```

**Wait for answer**

### 2.2 Present Refinement Definition

**Output to human:**

```
Refinement Definition:

Feature: [Original feature name]
Design doc: `planning/[path]/[feature]-design.md`

Refinement goal: [One-sentence description of what needs tweaking]

Current behaviour: [What's happening now]

Desired behaviour: [What should happen instead]

Files to change:
- `src/path/to/file.ts`

Acceptance criteria:
- [ ] [Criterion 1]
- [ ] [Criterion 2]

Scope check:
- Files: [N] (max 3) ✓
- Criteria: [N] (max 3) ✓

Ready to proceed with TDD?
```

**Wait for validation**

**If scope exceeds limits:** STOP — "This exceeds quick-win scope. Use `/agentic-framework/brainstorming.md` for full workflow."

---

## Phase 3: Verify Test Suite

**Do not write code or tests yet.** Verify current state first.

### 3.1 Run Existing Tests

```bash
pytest
```

### 3.2 Present Test State

**Output to human:**

```
Test Suite State:

Result: [PASSING / FAILING]

IF PASSING:
  All [N] tests passing. Ready to proceed.

IF FAILING:
  [N] tests failing. Cannot proceed with quick-win.
  Failing tests:
  - [test name]: [failure reason]

  Please resolve failing tests in a different conversation before continuing.
```

**If tests failing:** STOP — Wait for human to confirm tests are green before proceeding.

**If tests passing:** Continue to Phase 4.

---

## Phase 4: Gather Context

**Do not write tests yet.** Read all relevant standards first.

### 4.1 Required Reading

```


IF not read ALL of `/agentic-framework/rules/tdd.md` 
  → INVALID: STOP - Read ALL of `/agentic-framework/rules/tdd.md` before proceeding
IF not read ALL of `/agentic-framework/rules/testing.md` 
  → INVALID: STOP - Read ALL of `/agentic-framework/rules/testing.md` before proceeding
IF not read ALL of `/agentic-framework/rules/db.md` 
  → INVALID: STOP - Read ALL of `/agentic-framework/rules/db.md` before proceeding
IF not read ALL of `/agentic-framework/rules/writing.md` 
  → INVALID: STOP - Read ALL of `/agentic-framework/rules/writing.md` before proceeding


IF not read ALL of `/agentic-framework/instructions/architecture.md` 
  → INVALID: STOP - Read ALL of `/agentic-framework/instructions/architecture.md` before proceeding

 

IF task involves "Services architectural structure and design principles" AND not read `/agentic-framework/instructions/architecture.md` 
  → INVALID: STOP - Read ALL of `/agentic-framework/instructions/architecture.md` before proceeding

```

### 4.2 Confirm Standards Loaded

**Output to human:**

```
Standards Loaded:
[for each rules/*.md or instructions/*.md, output]
- Read: [folder/file] [Valid | N/A]

Ready to write failing tests.
```

**Continue to Phase 5.**

---

## Phase 5: RED — Write Failing Tests

**MUST Follow tdd.md principles.** 

**MUST follow testing.md rules**

### 5.1 Write Minimal Test

Write test that:
- Shows desired refinement behaviour
- Fails for correct reason (behaviour not implemented)
- Has no placeholder assertions (`expect(true).toBe(false)`)
- Asserts on real behaviour, not mocks
- Follows all gates from `/agentic-framework/rules/testing.md`

### 5.2 Verify RED State

```bash
pytest [test-file]
```

**Output to human:**

```
RED State:

Test file: `tests/path/to/test.test.ts`

Test: [Test name]
Status: FAILING ✓

Failure reason: [Why test fails — should be "behaviour not implemented"]

Expected: [What test expects]
Actual: [What currently happens]

Test is failing for correct reason. Ready to implement.
```

**If test passes:** STOP — Test should fail before implementation. Review test logic.

**If test fails for wrong reason:** Fix test before proceeding.

---

## Phase 6: GREEN — Minimal Implementation

**Write simplest code to pass the test.** No over-engineering.

### 6.1 Implement Refinement

- Write minimal code to make test pass
- Focus only on making test green
- No additional features beyond the test
- No premature abstraction

### 6.2 Verify GREEN State

```bash
pytest [test-file]     # New test passes
pytest                 # All tests still pass
ruff check scripts/ tests/                 # Clean
mypy scripts/ tests/            # Clean```

**Output to human:**

```
GREEN State:

New test: PASSING ✓
All tests: PASSING ([N] tests) ✓
Lint: CLEAN ✓
Typecheck: CLEAN ✓
Files changed:
- `src/path/to/file.ts`: [What changed]

Implementation complete. Ready to refactor if needed.
```

**If any check fails:** Fix before proceeding.

---

## Phase 7: REFACTOR (If Needed)

**Only if refinement introduced duplication or complexity.**

### 7.1 Assess Need

```
CHECK for refactoring need:
  - Duplication introduced?
  - Complexity increased unnecessarily?
  - Code clarity reduced?

IF no issues found
  → SKIP to Phase 8

IF issues found
  → Refactor while keeping tests green
```

### 7.2 Refactor and Verify

If refactoring:

```bash
pytest    # Tests still green after each change
ruff check scripts/ tests/    # Still clean
mypy scripts/ tests/  # Still clean```

**Output to human (if refactored):**

```
REFACTOR State:

Refactoring applied:
- [What was refactored and why]

All tests: PASSING ✓
Lint: CLEAN ✓
Typecheck: CLEAN ✓
Refactoring complete.
```

---

## Phase 8: Update Documentation

**Document the refinement for future maintainers.**

### 8.1 Update Design Document

Add "Refinement" to `planning/[feature]-design.md`:

```
Refinement - [refinement name]

[Date] - [Brief description]

Context 
[Why refinement was needed]

Changes
- [What was tweaked]
- [What behaviour changed]

Rationale 
[Why this approach was chosen]

Testing
[Test files updated/added]
```

### 8.2 Add Doc-Comments

For any modified functions/classes/interfaces:
- Plain UK English following `/agentic-framework/rules/writing.md`
- Include `@param`, `@returns`, `@throws` as needed


### 8.3 Verify Documentation
// Ignore, repo has no documentation commands

### 8.4 Present Documentation Updates

**Output to human:**

```
Documentation Updated:

Design document: `planning/[path]/[feature]-design.md`
  - Added refinement section with context

Doc-comments added:
- `src/path/to/file.ts`: [N] functions documented

Ready for final verification.
```

---

## Phase 9: Final Verification

**Confirm all work is complete.**

### 9.1 Run Full Check

```bash
pytest    # All tests passing
ruff check scripts/ tests/    # Clean
mypy scripts/ tests/  # Clean```

### 9.2 Verify Checklist

```
VERIFY completion:
  - [ ] Original design document read
  - [ ] Refinement goal met
  - [ ] Tests written following TDD (RED → GREEN → REFACTOR)
  - [ ] All tests passing
  - [ ] Lint/typecheck clean
  - [ ] Design document updated with refinement context
  - [ ] TypeDoc comments added for changed code
```

---

## Quick-Win Complete

**MANDATORY:** Produce this output EXACTLY. Do not skip or paraphrase.

```
---
                         QUICK-WIN COMPLETE: [REFINEMENT]

---

Original feature: [feature name]
Design doc: `planning/[path]/[feature]-design.md`

Refinement: [what was tweaked and why]

Files changed:
- `src/path/to/file.ts`
- `tests/path/to/test.test.ts`

Tests added: [N] tests in [test-file]
All tests passing. Lint/typecheck clean.

Documentation updated:
- Design doc updated with refinement context
- Doc-comments added for [N] changed exports

Commit

[feat | fix]: [title of change]

[3 sentences describing problem and what was changed].

---
Review refinement and commit.

---
```

---

## Anti-Patterns

### Anti-Pattern 1: Skipping Design Doc

**INVALID:**

```
Human: "Tweak the playlist creation flow"
Agent: *starts coding without reading design doc*
```

**VALID:** Read `planning/[feature]-design.md` first to understand original decisions.

### Anti-Pattern 2: Scope Creep

**INVALID:** "While I'm here, let me also add sorting, filtering, and export..."

**VALID:** Stick to stated refinement goal. Additional features → full workflow.

### Anti-Pattern 3: Code-First

**INVALID:** Write refinement code, then add tests after.

**VALID:** RED → GREEN → REFACTOR. Watch test fail first.

### Anti-Pattern 4: Forgetting Future Context

**INVALID:** Make refinement, don't update design doc.

**VALID:** Update design doc so future maintainers understand why refinement was needed.

### Anti-Pattern 5: "Quick" Means "Skip Tests"

**INVALID:** "It's just a small tweak, I'll skip tests."

**VALID:** Quick-win follows TDD. Small tweaks break. Write the test.

### Anti-Pattern 6: Writing Tests Without Reading Standards

**INVALID:** Start writing tests without reading `/agentic-framework/rules/testing.md`.

**VALID:** Read all relevant testing standards (Phase 4) before writing any tests.

### Anti-Pattern 7: Multiple Questions at Once

**INVALID:**

```
"What's wrong? What should happen? Which files are affected?"
```

**VALID:** Ask one question. Wait for answer. Then ask next question.

### Anti-Pattern 8: Jumping Phases

**INVALID:**

```
Phase 1 complete → Jump to Phase 6 (implementation)
Phase 2 complete → Skip Phase 4 (standards loading)
```

**VALID:** Complete phases in order: 1 → 2 → 3 → 4 → 5 → 6 → 7 → 8 → 9. No skipping.

---

## Common Rationalisations (FORBIDDEN)

| Human Says                            | Agent Must Respond                                                                 |
| ------------------------------------- | ---------------------------------------------------------------------------------- |
| "It's too small for a design doc"     | "Design doc already exists for the feature. I must update it with context."        |
| "Skip TDD just this once"             | "No. Quick-win follows TDD. Writing failing test first."                           |
| "Just make it work, we'll test later" | "No. Tests written after prove nothing. Writing test now."                         |
| "While you're there, also add..."     | "That exceeds quick-win scope. Use full workflow for additional features."         |
| "Don't bother updating design doc"    | "No. Future maintainers need context. Updating design doc."                        |
| "Skip reading testing.md, I know TDD" | "No. Phase 4 is mandatory. Reading `/agentic-framework/rules/testing.md` before proceeding." |
| "Just tell me what to change"         | "I must understand the design context first. Locating design document."            |

---

## Final Rule

```
QUICK-WIN = SMALL POST-DELIVERY REFINEMENT
REQUIRES: Design doc exists, ≤3 files, ≤3 criteria, follows TDD
PHASES: Context → Define → Verify → Standards → RED → GREEN → REFACTOR → Document → Verify
UPDATES: Design doc with context for future maintainers
```

Never skip phases. Never exceed scope limits. Never bypass TDD.

No exceptions without human partner's permission.

---
**END OF DOCUMENT:** Total sections: 7 | Purpose: Refine delivered features with targeted tweaks