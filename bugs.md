# Bug Investigation & Root Cause Tracing

## Overview

Bugs manifest deep in call stacks. Your instinct: fix where the error appears. That treats symptoms.

**Goal:** Trace backward through the call chain until you find the original trigger. Fix at source.

**NOT for:**

- New feature delivery → use [brainstorming.md](brainstorming.md)
- Unknown problems or uncertainty → use [investigate.md](investigate.md)
- Delivered features needing tweaks → use [quick-win.md](quick-win.md)
- Code quality concerns → use [refactor.md](refactor.md)

**Outputs:**

- Failing test reproducing the bug
- Fix applied at root cause
- Defence-in-depth validation (for complex bugs)
- Updated documentation (if design/plan affected)

---

## Table of Contents

- [Overview](#overview)
- [The Process](#the-process)
  - [Non-Negotiable Rules](#non-negotiable-rules)
  - [Entry Gate](#entry-gate)
- [Phase 1: Reproduce Bug](#phase-1-reproduce-bug)
- [Phase 2: Locate Symptom](#phase-2-locate-symptom)
- [Phase 3: Trace to Root Cause](#phase-3-trace-to-root-cause)
- [Phase 4: Plan Fix](#phase-4-plan-fix)
- [Phase 5: Execute Fix](#phase-5-execute-fix)
- [Phase 6: Verify & Document](#phase-6-verify--document)
- [Bug Fix Complete](#bug-fix-complete)
- [Anti-Patterns](#anti-patterns)
- [Common Rationalisations](#common-rationalisations-forbidden)
- [Defence-in-Depth Example](#defence-in-depth-example)
- [Quick Reference](#quick-reference)
- [Final Rule](#final-rule)

---

## The Process

### Non-Negotiable Rules

<CRITICAL_REQUIREMENT type="MANDATORY">

- You MUST write a failing test reproducing the bug before fixing
- You MUST READ `/agentic-framework/rules/testing.md` before writing any test
- You MUST apply all 5 gates from `/agentic-framework/rules/testing.md` to the reproducing test
- You MUST READ `/agentic-framework/instructions/error-handling.md` if the bug involves error handling, API failures, or error UI states
- You MUST trace to root cause before fixing — never fix at the symptom point
- You MUST evaluate complexity to determine if defence-in-depth is required
- You MUST  run `pytest`  to understand test failures
- You MUST update design/plan docs if the fix affects design intent or implementation

</CRITICAL_REQUIREMENT>

---

### ENTRY GATE

```
IF bug cannot be described with reproducible steps
  → INVALID: STOP - Gather reproduction steps from user first

IF test suite is currently failing (unrelated failures)
  → INVALID: STOP - Fix existing failures before adding new test

IF issue is unclear or uncertain (not a known bug)
  → INVALID: REDIRECT to `/agentic-framework/investigate.md`

IF issue is a small tweak to delivered feature
  → INVALID: REDIRECT to `/agentic-framework/quick-win.md`

READ repo documentation
  → `/agentic-framework/instructions/purpose.md` # Provides an overview of the goal and capabilities of the service
  → `/agentic-framework/instructions/architecture.md` # Services architectural structure and design principles
  → `/agentic-framework/rules/testing.md`  # Understand testing gates


IF bug has clear symptoms AND can be reproduced
  → VALID: Continue to Phase 1
```

---

## Phase 1: Reproduce Bug

**Write a failing test first. No test, no fix.**

### 1.1 Agent Actions

```

WRITE failing test that:
  - Reproduces the exact bug behaviour
  - Asserts on expected correct behaviour
  - Fails for the right reason (bug present)

RUN test:
  pytest <test-file-pattern>

VERIFY test fails as expected
```

### 1.2 Testing Gates Checklist

The reproducing test MUST pass all gates from `/agentic-framework/rules/testing.md`:

- [ ] Gate 1: Asserts on real behaviour (not mock existence)
- [ ] Gate 2: No test-only methods in production code
- [ ] Gate 3: Dependencies understood before mocking
- [ ] Gate 4: Mocks mirror complete real structure
- [ ] Gate 5: Test fails for correct reason (bug present, not typo)

### 1.3 Gate Check

```
IF test does not exist
  → INVALID: STOP - Write reproducing test first

IF test passes (bug not reproduced)
  → INVALID: STOP - Test must fail to prove bug exists

IF test fails for wrong reason (typo, missing import)
  → INVALID: STOP - Fix test, not bug

IF test fails for correct reason AND passes all testing gates
  → VALID: Continue to Phase 2
```

---

## Phase 2: Locate Symptom

**Find where the error manifests.**

### 2.1 Agent Actions

```
IDENTIFY symptom location:
  - Stack trace analysis
  - Error message location
  - Failing assertion point

IF location unclear:
  - Add console.error() debugging (not console.log)
  - Re-run test

DOCUMENT:
  Symptom location: [file:line]
  Error observed: [description]
```

### 2.2 Adding Stack Traces

When manual tracing stalls:

```typescript
async function problematicFunction(input: string) {
	const stack = new Error().stack;
	console.error("DEBUG:", {
		input,
		cwd: process.cwd(),
		stack,
	});
	// ... rest of function
}
```

**Use `console.error()` in tests.** Logger may be suppressed.

### 2.3 Gate Check

```
IF symptom location unknown
  → INVALID: STOP - Add stack trace logging, re-run test

IF symptom location identified with file:line reference
  → VALID: Continue to Phase 3
```

---

## Phase 3: Trace to Root Cause

**Follow the call chain backward. Find the original trigger.**

### 3.1 The Tracing Process

```
STARTING from symptom location:

1. Observe Symptom
   Error: [what error appears]
   Location: [file:line]

2. Find Immediate Cause
   [code that triggers the error]

3. Trace Call Chain Upward
   symptom_function()
     ← called_by()
       ← called_by()
         ← original_trigger()

4. Identify Bad Value
   [variable] = [bad value]
   [why this value is wrong]

5. Find Original Trigger
   [where the bad value originates]
   Root cause: [description]
```

### 3.2 Document Trace

**Output format:**

```
Trace Summary:

Symptom: [error at file:line]
  ↑
Immediate cause: [code at file:line]
  ↑
Call chain: [function] → [function] → [function]
  ↑
Bad value: [variable] = [value] at [file:line]
  ↑
Root cause: [original trigger at file:line]

Why: [explanation of how bad value propagates to symptom]
```

### 3.3 Gate Check

```
IF planning to fix at symptom point
  → INVALID: STOP - Trace one level up first

IF root cause identified (original trigger found)
  → VALID: Continue to Phase 4
```

---

## Phase 4: Plan Fix

**Assess complexity. Determine fix scope.**

### 4.1 Complexity Assessment

Evaluate the bug:

| Criteria | Simple Bug | Complex Bug |
|----------|------------|-------------|
| Fix type | Typo, off-by-one, wrong operator | Logic error, data flow issue |
| Entry points | Single entry point to buggy code | Multiple entry points possible |
| Severity | Nit-level (cosmetic, minor UX) | Blocking (crash, data loss, security) |
| Root cause | Clear, isolated | Subtle, easy to reintroduce |

### 4.2 Defence-in-Depth Decision

```
IF simple bug (all criteria match "Simple Bug"):
  → Single-point fix at root cause is sufficient

IF complex bug (any criteria match "Complex Bug"):
  → Defence-in-depth required:
    - Fix at root cause
    - Add validation at intermediate layers
    - Each layer that handles the bad value should validate
```

### 4.3 Document Fix Plan

**Output to human:**

```
Fix Plan:

Root cause: [file:line] — [description]

Complexity: [Simple / Complex]

Proposed fix:
- Root: [what to change at root cause]
{% if complex %}
- Layer 1: [validation to add]
- Layer 2: [validation to add]
{% endif %}
Files affected:
- [file1]
- [file2]

Ready to execute fix?
```

**Wait for validation**

---

## Phase 5: Execute Fix

**Apply fix at root cause. Add defence layers if complex.**

### 5.1 Execution Steps

```
FOR root cause fix:
  1. Make minimal change at root cause location
  2. Run reproducing test — should pass now
  3. Run full test suite — all tests green

IF complex bug, FOR each defence layer:
  1. Add validation at intermediate layer
  2. Run test suite — still green
  3. Verify validation catches bad value
```

### 5.2 Execution Checklist

During fix:

- [ ] Fix applied at root cause (not symptom)
- [ ] No behaviour changes beyond bug fix
- [ ] Defence-in-depth added (if complex bug)
- [ ] Each defence layer independently catches the issue

### 5.3 Gate Check

```
IF reproducing test still fails
  → INVALID: STOP - Revise fix

IF other tests now failing
  → INVALID: STOP - Fix broke something else, revise

IF complex bug AND only fixed at root (no defence layers)
  → INVALID: STOP - Add intermediate layer validation

IF reproducing test passes AND all tests green
  → VALID: Continue to Phase 6
```

---

## Phase 6: Verify & Document

**Confirm fix. Update documentation.**

### 6.1 Run Full Verification

```bash
pytest           # Full test suite — must pass
ruff check scripts/ tests/           # Lint clean
mypy scripts/ tests/      # Types clean
```

### 6.2 Documentation Updates

**Update design doc** (`planning/[feature]-design.md`) if fix affects:

- Design intent or architectural decisions
- Component structure or patterns
- Trade-offs or constraints discovered

**Update plan doc** (`planning/[feature]-plan.md`) if fix changes:

- Implementation details or file paths
- Test strategy specifics
- Dependencies or versions

**Format for design doc bug fix notes:**

```markdown
## Bug Fixes

### [Date] - [Brief description]

**Root cause:** [where the bug originated]

**Fix:** [what was changed at root and intermediate layers]

**Impact on design:** [None, or explain how design assumptions changed]
```

### 6.3 Final Checklist

- [ ] Reproducing test passes
- [ ] All tests green
- [ ] Lint clean
- [ ] Types clean
- [ ] Design doc updated (if design impact)
- [ ] Plan doc updated (if implementation changes)

---

## Bug Fix Complete

**MANDATORY:** Produce this output EXACTLY. Do not skip or paraphrase.

```
---
                            BUG FIX COMPLETE

---

Root cause: [where the bug originated]
Fix applied: [what was changed at root]
Defence added: [intermediate layer validations OR "N/A - simple bug"]

Reproducing test: `tests/path/to/file.test.ts`
All tests passing. Lint/typecheck clean.

Documentation updated:
- Design doc: [Updated with bug context / N/A - no design impact]
- Plan doc: [Updated with implementation changes / N/A - no plan exists]

## Commit

fix: [brief description of what was broken]

Body: 3 lines describing root cause identified, fix and defence-in-depth.
Construct from actual investigation and fix.

---
Review fix and commit.

---
```

---

## Anti-Patterns

### Anti-Pattern 1: Symptom Fix

**INVALID:**

```typescript
// Error appears here, add null check
if (!directory) directory = process.cwd();
```

**VALID:** Trace to where empty string originates. Fix there.

### Anti-Pattern 2: No Reproducing Test

**INVALID:**

```
User: "It's broken"
Agent: *fixes code without test*
```

**VALID:** Write failing test first. Watch it fail. Then fix.

### Anti-Pattern 3: Single-Point Fix for Complex Bugs

**INVALID:** Fix only at root cause for complex, blocking bugs with multiple entry points.

**VALID for complex bugs:** Add validation at root + each layer that could catch the bug.

**VALID for simple bugs:** Single-point fix at root cause (typo, off-by-one, nit-level).

### Anti-Pattern 4: Guessing

**INVALID:**

```
"Probably this variable is wrong"
*changes code*
```

**VALID:** Add logging, read stack trace, prove causation.

### Anti-Pattern 5: Reproducing Test Violates Testing Gates

**INVALID:**

```typescript
test("reproduces bug", () => {
	const mock = vi.fn();
	callFunction(mock);
	expect(mock).toHaveBeenCalled(); // Asserts on mock, not behaviour
});
```

**VALID:** Apply all 5 testing.md gates. Assert on real behaviour.

### Anti-Pattern 6: Skipping Phases

**INVALID:**

```
Phase 1 complete → Jump to Phase 5 (execute fix)
Found symptom → Fix immediately without tracing
```

**VALID:** Complete phases in order: 1 → 2 → 3 → 4 → 5 → 6. No skipping.

---

## Common Rationalisations (FORBIDDEN)

| Human Says                           | Agent Must Respond                                                                    |
| ------------------------------------ | ------------------------------------------------------------------------------------- |
| "Just fix it here"                   | "I must trace to root cause first."                                                   |
| "We'll add tests later"              | "Test reproducing bug comes first."                                                   |
| "It's obvious what's wrong"          | "Prove it. Add logging, capture stack trace."                                         |
| "One fix is enough"                  | "For complex bugs, defence-in-depth required. Simple bugs can use single-point fix."  |
| "Skip testing gates for bug repro"   | "Reproducing tests follow the same rules. See `/agentic-framework/rules/testing.md`." |
| "Just mock it to make the test pass" | "Must understand dependency first. Run with real implementation."                     |

---

## Defence-in-Depth Example

**Scenario:** Empty directory string passed through call chain

**Root cause fix:** Getter that throws if accessed before `beforeEach`

**Intermediate layers:**

- Layer 1: `Project.create()` validates directory not empty
- Layer 2: `WorkspaceManager` validates not empty
- Layer 3: `NODE_ENV` guard refuses git init outside tmpdir
- Layer 4: Stack trace logging before git init

Now the bug is impossible at four levels.

---

## Quick Reference

| Task               | Command / Location                    |
| ------------------ | ------------------------------------- |
| Run tests          | `pytest`                  |
| Run filtered tests | `pytest <pattern>`        |

---

## Final Rule

```
TRACE BACKWARD TO ROOT CAUSE. NEVER FIX AT SYMPTOM POINT.
```

Never guess. Never fix without a failing test. Never skip phases.

No exceptions without human partner's permission.

---
**END OF DOCUMENT:** Total sections: 10 | Purpose: Trace bugs to root cause and fix at source