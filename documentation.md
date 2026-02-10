# Phase 4: Documentation

## Table of Contents

- [Overview](#overview)
- [The Process](#the-process)
  - [Non-Negotiable Rules](#non-negotiable-rules)
  - [Entry Gate](#entry-gate)
- [Documentation Criteria](#1-documentation-criteria)
  - [Instruction Document Update Criteria](#11-instruction-document-update-criteria)
  - [Document Update Rules](#12-document-update-rules)
  - [When to Update Which Document](#13-when-to-update-which-document)
- [Checklist](#2-checklist)
- [Exit Gate](#exit-gate)
- [Phase 4 Complete Output](#phase-4-complete-output)

---

## Overview

This sub-skill guides the agent through documenting the work and marking the feature complete.

**Goal:** Document the work and mark feature complete.

---

## The Process

### Non-Negotiable Rules

<CRITICAL_REQUIREMENT type="MANDATORY">

- You MUST verify tests are green before documenting
- You MUST read `/agentic-framework/rules/writing.md` before proceeding
- You MUST update design and plan documents with implementation context
- You MUST add TypeDoc comments for all public exports
- You MUST update instruction documents ONLY when implementation introduced significant reusable patterns
- You MUST update README with important new behaviour
- You MUST set plan and test manifest status to "✅ Completed"
- You MUST produce the Phase Complete Output exactly as specified

</CRITICAL_REQUIREMENT>

---

### Entry Gate

````markdown

**Check test status**

```bash
pytest
```


IF Phase 3 exit gate not passed
  → STOP. "Phase 3 incomplete. Complete or skip refactoring first."

IF Phase 3 human decision not confirmed
  → STOP. "Awaiting human decision on Phase 3."

IF log shows any failures
  → STOP. "Tests not green. Return to Phase 3."

IF  not read `/agentic-framework/rules/writing.md`
  → INVALID: STOP - Read `/agentic-framework/rules/writing.md` before proceeding

VALID: Continue with Phase 4.
````

---

## 1. Documentation Criteria

### 1.1 Instruction Document Update Criteria

Only update instruction documents when implementation introduces **reusable patterns** or **structural decisions** that future agents must follow.

**Do NOT update for:**
- Feature-specific implementation details (those belong in design docs)
- One-off solutions or isolated fixes
- Obvious or standard patterns already implied
- Minor variations on existing documented patterns

**DO update when:**
- A new architectural boundary or layer is established
- A new pattern becomes the standard approach for the repo
- Existing documented patterns are superseded or contradicted
- Core structural assumptions change
- New error handling strategy emerges as best practice
- Database schema or access patterns are established
- UI component patterns or composition approaches are formalised

### 1.2 Document Update Rules

- **Design doc**: Update when implementation affects design intent (why/what decisions)
- **Plan doc**: Update with implementation changes (how details)
- **Agentic Framework Instruction Docs**: Update when implementation adds significant new approach

### 1.3 When to Update Which Document

Update **design doc** (`/planning/*-design.md`) when implementation revealed:
- Changes to design intent or architectural decisions
- Different component structure or patterns than planned
- New trade-offs or constraints discovered
- Deviations from original design approach
- Context for future work

Update **plan doc** (`/planning/*-plan.md`) when implementation involved:
- Different file paths or modifications than specified
- Adjusted test strategy specifics
- Added/changed dependencies or versions
- Modified execution details

---

## 2. Checklist

- [ ] Design document updated (`/planning/*-design.md`):
  - [ ] Implementation decisions and rationale captured
  - [ ] Deviations from original design documented with reasons
  - [ ] New patterns or approaches introduced during development
  - [ ] Known limitations or trade-offs discovered
  - [ ] Context for future work preserved
- [ ] Plan document updated (`/planning/*-plan.md`):
  - [ ] Implementation changes documented
  - [ ] Actual vs planned file modifications noted
  - [ ] Test strategy adjustments recorded
  - [ ] Dependency changes listed
- [ ] Instruction documents updated (only if implementation introduced significant reusable patterns):
  - [ ] `/agentic-framework/instructions/architecture.md` # Services architectural structure and design principles — Update if implementation added:
    - [ ] New architectural layers or module boundaries
    - [ ] New service patterns or component organisation approaches
    - [ ] Significant structural patterns agents must follow
    - [ ] Changes to dependency rules or communication patterns
    - [ ] New code organisation conventions
  - [ ] `/agentic-framework/instructions/error-handling.md` # Error handling patterns and conventions for the repository — Update if implementation added:
    - [ ] New error types or error classification
    - [ ] New error handling patterns or strategies
    - [ ] New error boundary implementations
    - [ ] Changes to error reporting, logging, or testing approaches
  - [ ] `/agentic-framework/instructions/purpose.md` # Provides an overview of the goal and capabilities of the service — Update if implementation:
    - [ ] Added new major capabilities that redefine repo scope
    - [ ] Changed core functionality or system boundaries
    - [ ] Modified primary use cases or system identity
- [ ] TypeDoc comments added in plain UK English (following `/agentic-framework/rules/writing.md`):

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

---

## Exit Gate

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

VALID: Output "Phase 4 Complete Output"
```

---

## Phase 4 Complete Output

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
**END OF DOCUMENT:** Total sections: 5 | Purpose: Document work and mark features complete