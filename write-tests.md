# Writing Test Manifests

## Overview

The test manifest is THE CORE document that governs delivery. Everything else — brainstorming, design, planning — exists to gather the information needed for this document.

**The test manifest defines what gets built.** The plan provides context; the test manifest provides the contract. Delivery phases verify against the test manifest, not the plan.

**Outputs:**

- `planning/[feature-name]-tests.md` — The authoritative test manifest

**Template:** `/agentic-framework/templates/test.md`

**Input:** Approved plan document (`planning/[feature-name]-plan.md`)

**Invocation:** "Write test manifest" or "Create test manifest for [feature]"

---

## Table of Contents

- [Overview](#overview)
- [Non-Negotiable Rules](#non-negotiable-rules)
- [Entry Gate](#entry-gate)
- [Phase 1: Context Extraction](#phase-1-context-extraction)
  - [Agent Actions (Silent)](#11-agent-actions-silent)
  - [Present Behaviour Inventory](#12-present-behaviour-inventory)
  - [Exit Gate — Context Extraction](#13-exit-gate--context-extraction)
- [Phase 2: Test Scenario Creation](#phase-2-test-scenario-creation)
  - [Process](#21-process)
  - [Scenario Structure](#22-scenario-structure)
  - [Complexity Ratings](#221-complexity-ratings)
  - [Coverage Requirements](#23-coverage-requirements)
  - [Present Draft Manifest](#24-present-draft-manifest)
  - [Exit Gate — Test Scenario Creation](#25-exit-gate--test-scenario-creation)
- [Phase 3: Validation](#phase-3-validation)
  - [Traceability Check](#31-traceability-check)
  - [Duplication Check](#32-duplication-check)
  - [Rules Alignment Check](#33-rules-alignment-check)
  - [Exit Gate — Validation](#34-exit-gate--validation)
- [Phase Complete Output](#4-phase-complete-output)
- [Common Test Gaps to Check](#common-test-gaps-to-check)
- [Violation Recovery](#violation-recovery)
- [What NOT to Do](#what-not-to-do)

---

## Non-Negotiable Rules

<CRITICAL_REQUIREMENT type="MANDATORY">

- You MUST have an approved plan document before creating a test manifest
- You MUST read all required rules and instructions before proceeding
- You MUST create bidirectional traceability between plan behaviours and test scenarios
- You MUST detect and flag semantic duplicates for human decision
- You MUST identify omissions from the plan document
- You MUST verify alignment with testing rules
- You MUST propose fixes when issues found and re-present for validation
- You MUST obtain human approval before the manifest is complete
- You MUST use UK English spelling throughout

</CRITICAL_REQUIREMENT>

---

## Entry Gate

```
IF plan document does not exist at planning/[feature-name]-plan.md
  → INVALID: STOP - Run write-plan skill first

IF plan document status is not "Approved"
  → INVALID: STOP - Plan requires human approval before test manifest creation

IF not read ALL of `/agentic-framework/rules/testing.md`
  → INVALID: STOP - Read ALL of `/agentic-framework/rules/testing.md` before proceeding
IF not read ALL of `/agentic-framework/rules/writing.md`
  → INVALID: STOP - Read ALL of `/agentic-framework/rules/writing.md` before proceeding

IF not read ALL of `/agentic-framework/instructions/architecture.md`
  → INVALID: STOP - Read ALL of `/agentic-framework/instructions/architecture.md` before proceeding
IF not read ALL of `/agentic-framework/instructions/error-handling.md`
  → INVALID: STOP - Read ALL of `/agentic-framework/instructions/error-handling.md` before proceeding

VALID: Continue to Phase 1
```

---

## Phase 1: Context Extraction

**Goal:** Extract all testable behaviours from the plan document.

### 1.1 Agent Actions (Silent)

```
READ plan document:
  - Extract objective (what problem this solves)
  - Extract all in-scope behaviours from Section 2
  - Extract test strategy overview from Section 3
  - Note out-of-scope items (must NOT have tests)
  - Identify modules/components mentioned

BUILD behaviour inventory:
  - Assign unique ID to each in-scope behaviour (B1, B2, B3...)
  - Note which module/file implements each behaviour
  - Flag behaviours that span multiple modules
```

### 1.2 Present Behaviour Inventory

**Output to human:**

```
Behaviour Inventory (extracted from plan):

| ID | Behaviour | Module | Plan Section |
|----|-----------|--------|--------------|
| B1 | [behaviour description] | [module path] | §2.1 |
| B2 | [behaviour description] | [module path] | §2.2 |
| ... | ... | ... | ... |

Total: [N] behaviours requiring test coverage

Out of scope (must NOT have tests):
- [out of scope item 1]
- [out of scope item 2]

Does this capture all testable behaviours from the plan?
```

**Wait for validation**

**If corrections needed:** Update inventory and re-present

### 1.3 Exit Gate — Context Extraction

```
IF behaviour inventory not validated by human
  → STOP. Wait for validation.

IF any in-scope behaviour missing from inventory
  → STOP. Add missing behaviours.

VALID: Continue to Phase 2
```

---

## Phase 2: Test Scenario Creation

**Goal:** Create test scenarios with explicit plan references for every behaviour.

### 2.1 Process

For each behaviour in the inventory:

1. **Identify test file** — Where tests for this module belong
2. **Create scenarios** — Success path, error conditions, edge cases
3. **Link to plan** — Each scenario references behaviour ID
4. **Apply testing rules** — Verify against `/agentic-framework/rules/testing.md`

### 2.2 Scenario Structure

Each test scenario MUST include:

```markdown
#### Test [M.N]: [Descriptive name in plain English]

**Plan Reference:** B[X] — [Behaviour description from inventory]
**Complexity:** [Low | Medium | High] — [one-line justification]

**Description:** [What behaviour is being tested]

**Setup:**
- [Precondition or test fixture needed]
- [Mock/stub configuration]

**Input:**
- [Parameter or action]

**Expected Output:**
- [Expected return value or state change]
- [Side effect that should occur]
```

### 2.2.1 Complexity Ratings

Assign one rating per scenario:

| Rating | Criteria |
|--------|----------|
| Low | Single unit, straightforward assertion, minimal setup |
| Medium | Multiple dependencies, mocking required, or multi-step setup |
| High | Integration-level, complex state, async flows, or multiple interacting systems |

The engineer reviews and amends ratings before approval. Include a one-line justification with each rating.

### 2.3 Coverage Requirements

For each behaviour, ensure:

- [ ] At least one success path scenario
- [ ] Error conditions tested (if behaviour can fail)
- [ ] Boundary conditions tested (null, empty, max, min)
- [ ] No scenarios for out-of-scope behaviours

### 2.4 Present Draft Manifest

**Output to human:**

Present each module's test scenarios for validation before proceeding to the next module.

```
Module: [module path]
Test file: [test file path]

[Test scenarios for this module]

Plan coverage for this module:

| Scenario | Behaviour | Complexity | Description |
|----------|-----------|------------|-------------|
| T1.1     | B1        | Low        | [brief description] |
| T1.2     | B1        | High       | [brief description] |
| T1.3     | B3        | Medium     | [brief description] |

Review complexity ratings. Amend if needed.
Does this coverage look correct for [module]?
```

**Wait for validation after each module**

### 2.5 Exit Gate — Test Scenario Creation

```
IF any module's scenarios not validated
  → STOP. Wait for validation.

IF any behaviour has zero test scenarios
  → STOP. Add missing scenarios.

VALID: Continue to Phase 3
```

---

## Phase 3: Validation

**Goal:** Verify traceability, detect duplicates, check rules alignment. Fix issues interactively.

### 3.1 Traceability Check

Build coverage matrix:

```
Coverage Matrix:

| Behaviour | Scenarios  | Complexity       | Status    |
|-----------|------------|------------------|-----------|
| B1        | T1.1, T1.2 | 1 Low, 1 High    | ✓ Covered |
| B2        | T2.1       | 1 Medium         | ✓ Covered |
| B3        | —          | —                | ✗ MISSING |

Complexity summary: [N] Low, [N] Medium, [N] High

Orphan scenarios (no plan reference):
- T4.1 — No matching behaviour in plan
```

**If issues found:**

1. List missing coverage
2. List orphan scenarios
3. Propose fixes:
   - Add scenarios for uncovered behaviours
   - Remove or reassign orphan scenarios
4. Apply fixes
5. Re-present coverage matrix
6. Loop until clean

### 3.2 Duplication Check

Detect semantic overlaps:

- Tests covering the same behaviour with different wording
- Tests with identical Setup + Input + Expected Output
- Tests in different modules testing the same code path

```
Potential duplicates detected:

1. T1.2 and T3.1 — Both test [behaviour] with [same setup]
   Recommendation: [merge / keep both with justification / remove one]

2. T2.3 and T2.4 — Identical expected output for different inputs
   Recommendation: [consolidate into parameterised test / keep separate]
```

**Present to human for decision.** Do not auto-resolve duplicates.

### 3.3 Rules Alignment Check

Verify against `/agentic-framework/rules/testing.md`:

- [ ] All assertions test real behaviour, not mock existence
- [ ] No placeholder assertions (expect(true).toBe(false))
- [ ] No test-only methods required in production code
- [ ] Each test is isolated and order-independent
- [ ] Coverage scope complete (success, error, boundary)

**If violations found:**

1. List each violation with scenario reference
2. Propose correction
3. Apply fix
4. Re-present for validation

### 3.4 Exit Gate — Validation

```
IF coverage matrix shows missing behaviours
  → STOP. Fix coverage gaps.

IF orphan scenarios exist without justification
  → STOP. Resolve orphans.

IF duplicates flagged but not resolved by human
  → STOP. Wait for human decision.

IF rules alignment check has failures
  → STOP. Fix violations.

VALID: Continue to Phase 4
```

---

## 4. Phase Complete Output

**MANDATORY:** Produce this output EXACTLY. Do not skip or paraphrase.

```
═══════════════════════════════════════════════════════════════════════════════
                    TEST MANIFEST COMPLETE: [FEATURE-NAME]
═══════════════════════════════════════════════════════════════════════════════

Document created:
- `planning/[feature-name]-tests.md`

Coverage:
- [N] behaviours from plan document
- [M] test scenarios across [X] modules

Complexity:
- Low: [N] scenarios
- Medium: [N] scenarios
- High: [N] scenarios

Traceability:
- All behaviours mapped to scenarios ✓
- No orphan scenarios ✓
- Coverage matrix included in document ✓

Validation:
- Duplicates: [none / N resolved]
- Rules alignment: passed ✓

## Commit

docs: [feature name]
[3 lines describing the new feature, goal and purpose]

───────────────────────────────────────────────────────────────────────────────
Review and commit test manifest. Start new conversation with:

Phase 1 - use /agentic-framework/deliver.md with /planning/[feature-name]-plan.md. Run Phase 1.
───────────────────────────────────────────────────────────────────────────────
```

---

## Common Test Gaps to Check

Before requesting approval, verify these patterns:

- **Multiple required fields**: If schema/type has required=[A, B, C], do you have tests for missing A, missing B, missing C?
- **Symmetric operations**: If code validates both directions (to/from, encode/decode, serialize/deserialize), are both tested?
- **Collection operations**: If code handles empty/single/multiple items, are all three cases tested?
- **Error boundaries**: Every documented error condition has a test expecting that error
- **State transitions**: If behaviour depends on state, test each valid transition

---

## Violation Recovery

Agent must detect violations and execute recovery automatically.

### Missing Plan Reference

**Detection:** Test scenario lacks "Plan Reference" field

**Recovery:**
1. STOP at this scenario
2. State: "VIOLATION: Test scenario has no plan reference"
3. IDENTIFY which behaviour this tests
4. ADD Plan Reference field
5. IF no matching behaviour → flag as potential orphan

### Orphan Scenario

**Detection:** Scenario references behaviour not in plan

**Recovery:**
1. STOP at this scenario
2. State: "VIOLATION: Orphan scenario — no matching plan behaviour"
3. ASK human: "Should this (A) be added to plan scope, (B) be removed, or (C) be reassigned to existing behaviour?"
4. WAIT for decision
5. Execute decision

### Coverage Gap

**Detection:** Behaviour in inventory has no test scenarios

**Recovery:**
1. STOP at validation phase
2. State: "VIOLATION: Behaviour B[X] has no test coverage"
3. CREATE scenarios for missing behaviour
4. PRESENT for validation
5. Loop until all behaviours covered

### Semantic Duplicate

**Detection:** Two scenarios test same behaviour with same approach

**Recovery:**
1. STOP at validation phase
2. State: "POTENTIAL DUPLICATE: T[X] and T[Y]"
3. PRESENT both scenarios side-by-side
4. ASK human for decision (merge / keep / remove)
5. WAIT — do not auto-resolve
6. Execute human decision

---

## What NOT to Do

- ❌ Create test manifest without approved plan
- ❌ Write test scenarios without plan references
- ❌ Skip traceability validation
- ❌ Auto-resolve duplicate scenarios without human decision
- ❌ Proceed with missing behaviour coverage
- ❌ Include scenarios for out-of-scope behaviours
- ❌ Use placeholder assertions in scenario expectations
- ❌ Skip rules alignment check

---

---
**END OF DOCUMENT:** Total sections: 7 | Purpose: Write test manifests from implementation plans