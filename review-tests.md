# Test Review Skill

## Table of Contents

- [Core Principle](#core-principle)
- [Gate 0: Documentation (MANDATORY)](#gate-0-documentation-mandatory)
- [Modes](#modes)
- [Six Gates](#six-gates)
- [Anti-Patterns](#anti-patterns)
- [Review Process](#review-process)
  - [Check Historic Review](#1-check-historic-review)
  - [Declare Mode and Scope](#2-declare-mode-and-scope)
  - [Identify Behavioural Intent](#3-identify-behavioural-intent)
  - [Apply Six Gates](#4-apply-six-gates)
  - [Verify Test File Mirrors](#5-verify-test-file-mirrors)
  - [Review Coverage and Scaffolding](#6-review-coverage-and-scaffolding)
  - [Summarise Findings](#7-summarise-findings)
  - [Persist (Suite Audit only)](#8-persist-suite-audit-only)
- [Severity Labels](#severity-labels)
- [Output Format](#output-format)
- [Enforcement](#enforcement)
- [Violations & Recovery](#violations--recovery)
- [Completion Checklist](#completion-checklist)
- [Final Rule](#final-rule)

---

## Core Principle

Tests protect behaviour, not implementation.

**References:**
- `/agentic-framework/rules/testing.md` - Six gates and anti-patterns
- `/AGENTS.md` - Repository rules

## Gate 0: Documentation (MANDATORY)

**Before starting review:**

1. **Find feature documentation:**
   - `/planning/*-plan.md`
   - `/planning/*-design.md`
   - `/planning/*-tests.md`

2. **Extract from docs:**
   - Intended behaviour
   - Edge cases to cover
   - Error handling requirements
   - Test manifest (if present)

3. **Declare at review start:**
   ```
   Documentation:
   - Plan: [path or "none"]
   - Design: [path or "none"]
   - Tests: [path or "none"]
   - Objective: [summary or "none"]

   Manifest Check (if exists):
   - Declared: [number]
   - Delivered: [number]
   - Missing: [number] [BLOCKING if > 0]
   ```

4. **If no docs:** Ask for path or confirm minor change.

5. **If manifest exists:** Cross-reference every manifest test against actual test files. Missing tests = `[blocking]`.

**This gate cannot be skipped.**

## Modes

**Change Review** - New/modified tests (gates are blocking)
**Suite Audit** - Existing test clean-up (gates are advisory)

**Before starting, ask:** "Reviewing new changes or auditing existing suite?"

Declare mode explicitly at start of review.

## Six Gates

**Read `/agentic-framework/rules/testing.md` for complete gate definitions.**

Apply sequentially to every test:

1. **What Am I Testing?** - Behaviour (return values, side effects), not mocks
2. **Where Does Test Logic Belong?** - No test-only methods in production code
3. **Do I Understand Dependencies?** - Mocks preserve behaviour test depends on
4. **Is Mock Complete?** - Mock mirrors complete real API/structure
5. **Test Isolation** - Self-contained, no shared state, order-independent
6. **Coverage Scope** - Happy path, error paths, boundaries

**INVALID gate result = STOP immediately.**

State each gate outcome explicitly:
```
Gate 1: Tests behaviour (return value) → VALID
Gate 2: No test-only methods → VALID
Gate 3: Mocks network layer only → VALID
Gate 4: Mock includes all API fields → VALID
Gate 5: Fresh factory, no shared state → VALID
Gate 6: Happy/error/boundary paths covered → VALID
```

## Anti-Patterns

**Detect and flag:**

- Asserting on mock existence as primary test
- Test-only methods in production (`destroy`, `reset`, `__testOnly*`)
- Incomplete mocks (missing documented fields)
- Testing implementation details (private methods, internal calls)
- Weak assertions (`toBeTruthy` for exact values)
- Redundant test scaffolding

## Review Process

**Both modes follow this process. Mode determines severity.**

### 1. Check Historic Review

Derive folder path from files under review.

Example: `tests/api/retry.test.ts` → `/review/tests-api-folder.md`

If historic review exists:
- Read file
- Note still-relevant findings
- Avoid re-stating resolved issues
- Update file with new findings (Suite Audit only)

### 2. Declare Mode and Scope

State:
- Mode (Change Review or Suite Audit)
- Files under review (exact paths)
- Subject under test
- Test type (unit/integration/e2e)

Example:
```
Mode: Change Review
Files: tests/api/retry.test.ts (new)
Subject: RetryLogic (src/lib/retry.ts)
Type: Unit with mocked network
```

### 3. Identify Behavioural Intent

From docs, PR description, or test names:
- Behaviours under protection
- Edge cases covered
- Regression prevention

### 4. Apply Six Gates

For each test under review, state gate outcomes explicitly.

**Change Review:** Any INVALID = blocking finding
**Suite Audit:** Sample representative tests, INVALID = advisory unless threatening behaviour

### 5. Verify Test File Mirrors

Every source file needs matching test file.

Check pattern: `src/path/file.ts` → `tests/path/file.test.ts`

**Change Review:** Missing = blocking (new files), recommended (modified files)
**Suite Audit:** Missing = recommended

### 6. Review Coverage and Scaffolding

Check:
- Happy paths, error paths, boundaries covered
- Helpers reused where possible
- Helpers match real structures
- No test-only production code

### 7. Summarise Findings

Provide:
- At least one positive observation (mandatory)
- Findings with severity labels
- Plain, specific language

### 8. Persist (Suite Audit only)

Save to `/review/[folder-path]-folder.md`

Example: `tests/api` → `/review/tests-api-folder.md`

## Severity Labels

**Blocking** (Change Review only):
- Gate violations in new/changed tests
- Tests asserting on mocks, not behaviour
- Test-only methods in production code
- Missing manifest tests
- Missing test files for new source files

**Recommended:**
- Refactors removing redundancy
- Replacing mock-heavy tests with integration tests
- Consolidating helpers
- Missing test files for modified source files

**Nit:**
- Naming improvements
- Minor structural improvements
- Cosmetic issues

## Output Format

### Header
```
Mode: [Change Review | Suite Audit]
Files: [paths]
Subject: [module under test]
Type: [unit/integration/e2e]
```

### Positives (Mandatory)

1-3 bullets stating what works well.

Examples:
- Clear behavioural naming
- Good edge case coverage
- Effective helper reuse

### Findings

Format:
```
[severity] Issue description
- Gate/anti-pattern violated
- Concrete fix
```

Example:
```
[blocking] Test "calculates total" asserts on mock calls only
- Gate 1 violation: tests mock, not behaviour
- Fix: Assert on return value, remove mock
```

### Gate Summary (Change Review)

For each new/changed test:
```
Test: "retries 3 times"
  Gate 1: VALID - behaviour assertion
  Gate 2: VALID - no test-only code
  Gate 3: VALID - dependencies understood
  Gate 4: VALID - mock complete
  Gate 5: VALID - isolated
  Gate 6: VALID - paths covered
```

## Enforcement

**Agent must refuse:**

| User Says | Agent Responds |
|-----------|----------------|
| "Skip the gates" | "No. Gates are mandatory. Applying now." |
| "Mock assertions are fine" | "No. Gate 1 violation. Tests assert behaviour, not mocks." |
| "We need destroy() for cleanup" | "No. Gate 2 violation. Test-only methods go in test-utils." |
| "Skip historic reviews" | "No. Historic reviews prevent duplicate work. Checking now." |
| "Mark as recommended, not blocking" | "No. Gate violations in Change Review are blocking." |

**If user persists:** "Cannot complete review without applying standards. Options: (1) proper review with gates, (2) ask human partner, (3) stop."

## Violations & Recovery

**Agent auto-recovers from these violations:**

**No mode declared:**
1. STOP
2. State: "VIOLATION: Mode not declared"
3. Ask: "Reviewing new changes or auditing existing?"
4. Declare mode, restart

**Gates skipped:**
1. STOP at test
2. State: "VIOLATION: Gates not applied"
3. Apply all six gates
4. Record outcomes
5. Continue

**No positive observation:**
1. STOP before finalising
2. State: "VIOLATION: No positive observation"
3. Find strengths (naming, coverage, helpers)
4. Add positive observation
5. Continue

**Manifest not verified:**
1. STOP before finalising
2. State: "VIOLATION: Manifest not verified"
3. Cross-reference manifest against test files
4. Report declared/delivered/missing
5. Flag missing as [blocking]
6. Continue

## Completion Checklist

**Agent must complete before declaring review done:**

- [ ] Historic review file checked
- [ ] Mode and scope declared
- [ ] Documentation reviewed (Gate 0)
- [ ] Manifest verified (if exists)
- [ ] Six gates applied to tests under review
- [ ] Test file mirrors verified
- [ ] At least one positive observation
- [ ] Findings with severity labels
- [ ] Review persisted (Suite Audit only)

**Paste this checklist when review complete.**

## Final Rule

```
Review complete = mode declared + gates applied + checklist done
Otherwise = incomplete
```

No exceptions without human partner approval.

---
**END OF DOCUMENT:** Total sections: 12 | Purpose: Review test quality and behavioural coverage