# Refactoring & Code Health Skill

## Overview

Refactoring improves the internal structure of the code **without changing its externally observable behaviour**. It is the primary mechanism for controlling technical debt, improving readability, and keeping the codebase scalable as features grow.

**Goal:** Transform code into cleaner, more maintainable structure while preserving all existing behaviour.

**NOT for:**

- New feature delivery → use [brainstorming.md](brainstorming.md)
- Known bugs with clear symptoms → use [bugs.md](bugs.md)
- Delivered features needing tweaks → use [quick-win.md](quick-win.md)
- Unknown problems or uncertainty → use [investigate.md](investigate.md)

**Outputs:**

- Refactor Report (presented to human for approval)
- Incremental commits with passing tests

**Workflow integration:** This skill is used as either:
 - a sub-skill in **Phase 4: Refactor** of `deliver.md`
 - run as a stand-alone skill.

---

## Table of Contents

- [Overview](#overview)
- [The Process](#the-process)
  - [Non-Negotiable Rules](#non-negotiable-rules)
  - [Entry Gate](#entry-gate)
- [Phase 1: Discover Refactoring Targets](#phase-1-discover-refactoring-targets)
  - [Agent Actions](#11-agent-actions)
  - [Categorise Findings from Lint Output](#12-categorise-findings-from-lint-output)
  - [Present Findings](#13-present-findings)
- [Phase 2: Check Design Principles & Architecture](#phase-2-check-design-principles--architecture)
  - [DRY (Don't Repeat Yourself)](#21-dry-dont-repeat-yourself)
  - [SRP (Single Responsibility Principle)](#22-srp-single-responsibility-principle)
  - [OCP (Open/Closed Principle)](#23-ocp-openclosed-principle)
  - [KISS (Keep It Simple)](#24-kiss-keep-it-simple)
  - [LoD (Law of Demeter)](#25-lod-law-of-demeter)
  - [Architectural Violations](#26-architectural-violations)
  - [Incomplete Implementation](#27-incomplete-implementation-anti-pattern-11)
  - [Present Design Principle Findings](#28-present-design-principle-findings)
- [Phase 3: Generate Refactor Report](#phase-3-generate-refactor-report)
  - [Compile Report](#31-compile-report)
  - [Validate Report Completeness](#32-validate-report-completeness)
- [Phase 4: Human Approval](#phase-4-human-approval)
  - [Present Options](#41-present-options)
  - [Gate Check](#42-gate-check)
- [Phase 5: Execute Approved Refactors](#phase-5-execute-approved-refactors)
  - [Execution Loop](#51-execution-loop)
  - [Execution Checklist](#52-execution-checklist)
  - [Report Progress](#53-report-progress)
- [Phase 6: Verify Post-Refactor Stability](#phase-6-verify-post-refactor-stability)
  - [Run Full Verification](#61-run-full-verification)
  - [Final Checklist](#62-final-checklist)
  - [Refactor Complete Script](#63-refactor-complete-script)
  - [Refactor Skipped Script](#64-refactor-skipped-script)
- [Anti-Patterns](#anti-patterns)
- [Common Rationalisations](#common-rationalisations-forbidden)
- [Design Principles Reference](#design-principles-reference)
- [Approved Refactoring Patterns](#approved-refactoring-patterns)
- [Final Rule](#final-rule)

---

## The Process

### Non-Negotiable Rules

<CRITICAL_REQUIREMENT type="MANDATORY">

- You MUST run `ruff check scripts/ tests/` FIRST to discover refactoring targets — warnings and errors are important metrics
- You MUST NOT estimate metrics (complexity, function length) — always use lint output
- You MUST systematically check design principles (DRY, SRP, OCP, KISS, LoD) and architecture
- You MUST confirm tests are green before refactoring
- You MUST NOT change behaviour without a test proving behaviour changed
- You MUST perform refactors in **small, reversible steps**
- You MUST update existing TypeDocs if renaming or moving code 
- You MUST NOT introduce new abstractions unless demanded by duplication or complexity
- You MUST ensure architectural, UI, and import-layer rules remain valid after refactor
- You MUST provide at least one positive observation in any Refactor Report output
- You MUST present refactor report to human and await approval before executing

</CRITICAL_REQUIREMENT>

---

### ENTRY GATE

```
IF test suite is failing
  → INVALID: STOP - Refactor forbidden until green

IF refactor changes behaviour (API contract, output, domain logic)
  → INVALID: STOP - Write tests capturing new behaviour before modifying code

IF refactor justification is vague ("clean up", "felt messy", "unique contextual requirements")
  → INVALID: STOP - Provide a measurable reason (duplication, complexity > 10, file > 500 lines)

READ Repo Structure documents:
  - `/agentic-framework/instructions/purpose.md` # Provides an overview of the goal and capabilities of the service
  - `/agentic-framework/instructions/architecture.md` # Services architectural structure and design principles

READ Original documents to understand "refactor scope":
  - `/planning/[feature-name]-design.md` # Original design document
  - `/planning/[feature-name]-plan.md` # Original delivery plan

IF "refactor scope" involves error handling
  → READ: `/agentic-framework/instructions/error-handling.md` # Error handling patterns and conventions for the repository


IF tests are green AND refactor preserves behaviour AND justification is measurable
  → VALID: Continue to Phase 1
```

---

## Phase 1: Discover Refactoring Targets

**Do not skip or estimate. Lint output is mandatory.**

### 1.1 Agent Actions

**Format code before refactoring:**

```bash
black scripts/ tests/                     # Auto-format all code
```

Formatting first ensures refactoring diffs show logic changes, not style changes.

**Auto-fix linting issues before refactoring:**

```bash
ruff check --fix scripts/ tests/                   # Fix auto-fixable lint issues
```

**Run verification and gather metrics:**

```bash
pytest           # Verify green (entry gate)
ruff check scripts/ tests/           # GET METRICS — this is the source of refactoring targets
mypy scripts/ tests/      # Verify clean```

### 1.2 Categorise Findings from Lint Output

From the lint output, list each warning:

| Lint Rule | Severity | Target |
|-----------|----------|--------|
| `complexity` > 10 | blocking | Must fix |
| `max-lines-per-function` > 100 | blocking | Must fix |
| `no-nested-ternary` | recommended | Must fix |
| Other warnings | nit | Must fix |

**Lint warning mapping:**

- `max-lines-per-function` → Function too long
- `complexity` → Cyclomatic complexity exceeded
- `no-nested-ternary` → Nested ternary expressions
- Other warnings → Review and categorise

Note that there is ZERO tolerance for lint errors or warnings.

### 1.3 Present Findings

**Output to human:**

```
Lint Findings Summary:

Lint command output captured.

Blocking issues:
- [Issue]: [File:line] — [Metric value]

Recommended fixes:
- [Issue]: [File:line] — [Metric value]

Nits:
- [Issue]: [File:line] — [Metric value]

Proceeding to design principle checks.
```

**If lint is clean (zero warnings):** You must still complete Phase 2 (design principle checks) before generating the report.

---

## Phase 2: Check Design Principles & Architecture

**This phase is mandatory.** Systematically check for violations that lint doesn't catch.

### 2.1 DRY (Don't Repeat Yourself)

- [ ] Search for duplicated logic patterns across files
- [ ] Perform **side-by-side comparison** before dismissing duplication
- [ ] Check for similar function signatures with different names
- [ ] Look for copied validation, transformation, or formatting logic

**Evidence required:** If claiming "not duplicated", provide side-by-side comparison showing actual differences.

### 2.2 SRP (Single Responsibility Principle)

- [ ] Check if functions/modules mix unrelated responsibilities
- [ ] Look for methods handling validation + IO + transformation together
- [ ] Identify low cohesion (unrelated operations in same module)

**Examples:**

- Repo method that validates, transforms, AND persists
- Component that fetches data, formats it, AND renders UI
- Service that handles multiple unrelated domain operations

### 2.3 OCP (Open/Closed Principle)

- [ ] Identify switch statements that require modification to extend
- [ ] Look for if/else chains that grow with new cases
- [ ] Check for hardcoded type checks instead of polymorphism

**Symptom:** Adding a new type/variant requires modifying existing code in multiple places.

### 2.4 KISS (Keep It Simple)

- [ ] Spot unnecessarily complex implementations
- [ ] Find metaprogramming/reflection where simple loops/conditionals suffice
- [ ] Identify over-engineered solutions to simple problems

**Note:** This is about implementation complexity, NOT abstraction (YAGNI is design-phase).

### 2.5 LoD (Law of Demeter)

- [ ] Search for method chains: `a.b().c().d()`
- [ ] Look for code reaching through multiple layers
- [ ] Check for direct access to nested properties

**Pattern:** `object.getX().getY().getZ().doThing()` violates LoD.

### 2.6 Architectural Violations

- [ ] **Cross-layer imports:** Check Atomic Design boundaries (atoms ← molecules ← organisms ← templates ← pages)
- [ ] **API layering:** Verify routes → services → repos flow (no layer skipping)
- [ ] **Build surfaces:** Ensure public/internal boundaries respected
- [ ] **Atomic reimplementation (Anti-Pattern 8):** Higher-level components must compose lower levels, not reimplement them

### 2.7 Incomplete Implementation (Anti-Pattern 11)

- [ ] **Placeholder comments:** Search for `// Additional`, `// TODO: add remaining`, `// See ... for`
- [ ] **Incomplete interfaces:** Compare interfaces against their source of truth (schema, API docs)
- [ ] **Deferred work:** No comments implying "more to come" — implement fully or remove

**Check for:**

- Molecule importing from organism/template/page
- API route directly calling repository
- Organism with 30+ lines of logic that parallels a molecule's functionality
- Custom render functions that duplicate existing component capabilities

### 2.8 Present Design Principle Findings

**Output to human:**

```
Design Principle Analysis:

DRY violations:
- [Finding with file:line references or "None found"]

SRP violations:
- [Finding with file:line references or "None found"]

OCP violations:
- [Finding with file:line references or "None found"]

KISS violations:
- [Finding with file:line references or "None found"]

LoD violations:
- [Finding with file:line references or "None found"]

Architectural violations:
- [Finding with file:line references or "None found"]

Incomplete implementation:
- [Finding with file:line references or "None found"]

Ready to generate refactor report.
```

---

## Phase 3: Generate Refactor Report

**Combine lint findings and design principle analysis into a structured report.**

### 3.1 Compile Report

```text
## Refactor Report

### Findings

| Severity | Issue | Metric | Recommendation |
|----------|-------|--------|----------------|
| [blocking] | ... | ... | ... |
| [recommended] | ... | ... | ... |
| [nit] | ... | ... | ... |

### Proposed Changes

1. [Change description] — [Files affected] — [Risk: low/medium/high]
2. [Change description] — [Files affected] — [Risk: low/medium/high]
3. [Change description] — [Files affected] — [Risk: low/medium/high]

### Metrics Summary

| Metric | Current | Target | Status |
|--------|---------|--------|--------|
| Max function length | X lines | ≤75 | ✓/✗ |
| Max file length | X lines | ≤500 | ✓/✗ |
| Cyclomatic complexity | X | ≤10 | ✓/✗ |
| Duplication (DRY) | X instances | 0 | ✓/✗ |
| SRP violations | X instances | 0 | ✓/✗ |
| Cross-layer imports | X instances | 0 | ✓/✗ |
| LoD violations (method chains) | X instances | 0 | ✓/✗ |

### Positives

- [At least one concrete positive observation]
- [Another positive if applicable]
```

### 3.2 Validate Report Completeness

```
IF report has no Positives section
  → INVALID: STOP - Add at least one positive observation

IF metrics are estimated instead of measured
  → INVALID: STOP - Re-run lint and use actual output

IF report is complete with measured metrics and positives
  → VALID: Continue to Phase 4
```

---

## Phase 4: Human Approval

**Do not proceed until human responds.**

### 4.1 Present Options

**Output to human:**

```
⛔ HUMAN DECISION REQUIRED

Based on the refactor report above, select one option:

  [A] Proceed with ALL refactors (blocking + recommended + nits)
  [B] Proceed with BLOCKING refactors only
  [C] Proceed with BLOCKING + RECOMMENDED (skip nits)
  [D] Skip refactoring — include justification
  [E] Request more detail on specific items

Awaiting human selection...
```

### 4.2 Gate Check

```
IF human has not selected an approval option
  → INVALID: STOP - Await human decision

IF human selected option D (skip)
  → STOP: Skip Refactoring.

  IF `refactor.md` was run as a sub-skill of `deliver.md`
    → GOTO `/agentic-framework/deliver.md` "§6.4 Phase 3 Skipped Output"
  
  IF `refactor.md` was NOT run as a sub-skill
    → GOTO "

IF human selected option E (more detail)
  → VALID: Provide requested detail, re-present options

IF human selected option A, B, or C
  → VALID: Continue to Phase 5 with approved scope
```

**Wait for validation**

---

## Phase 5: Execute Approved Refactors

**Small steps only. Each change must be individually testable.**

### 5.1 Execution Loop

For each approved change:

```
1. Make single, small change

2. Run tests:
   pytest [filename]    # Verify green
3. Run lint:
   ruff check scripts/ tests/               # Verify clean
4. Run typecheck:
   mypy scripts/ tests/          # Verify clean
5. If renaming, update existing Doc-Comments to match new names
6. Move to the next change

IF step breaks behaviour
  → STOP → Rollback → Adjust plan
```

### 5.2 Execution Checklist

During each refactor step:

- [ ] Step is minimal and individually test-safe
- [ ] Naming improved
- [ ] Responsibilities clarified
- [ ] No behavioural changes detected
- [ ] Architecture boundaries preserved
- [ ] Design principles preserved (DRY, SRP, OCP, KISS, YAGNI, LoD)
- [ ] Existing Doc-Comments updated if names changed
- [ ] No placeholder comments implying incomplete code (Anti-Pattern 11)

### 5.3 Report Progress

**Output to human after each significant change:**

```
Refactor Progress:

Completed:
- [Change 1]: [Result]
- [Change 2]: [Result]

In progress:
- [Current change]

Remaining:
- [Change N]

Tests: [Passing/Failing]
Lint: [Clean/Warnings]
```

---

## Phase 6: Verify Post-Refactor Stability

**Confirm all quality gates pass after refactoring.**

### 6.1 Run Full Verification

```bash
pytest           # Full test suite
ruff check scripts/ tests/           # Clean lint
mypy scripts/ tests/      # Clean types```

### 6.2 Final Checklist

- [ ] Tests green
- [ ] Lint and type check clean
- [ ] Coverage not reduced
- [ ] Complexity score decreased (or unchanged if already good)
- [ ] No new TODOs or commented-out code

IF §6.2 Final Checklist all complete
  → VALID - GOTO "§6.3 Refactor Complete Script"

### 6.3 Refactor Complete Script

**MANDATORY:** Output this EXACTLY. Do not skip or paraphrase.

```
---
                          PHASE 4 REFACTOR COMPLETE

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
Review refactors and commit. 

[If refactor was called as a sub-skill of deliver.md]
Start new conversation with:
Phase 4 - use /agentic-framework/deliver.md with /planning/[feature-name]-plan.md. Run Phase 4.

---
```

### 6.4 Refactor Skipped Script

**MANDATORY:** Output this EXACTLY. Do not skip or paraphrase.

```
---
                          REFACTOR SKIPPED

---

No Changes made.

---

## Anti-Patterns

### Anti-Pattern 1: "Big Bang" Refactor

Large unreviewable changes.
**Fix:** Split into atomic steps.

### Anti-Pattern 2: Behaviour Drift

Tests still pass because coverage is weak.
**Fix:** Strengthen tests **before refactoring**.

### Anti-Pattern 3: Abstraction Inflation

Introducing helpers, classes, or hooks without pressure from duplication or clarity.
**Fix:** YAGNI. Remove unused abstractions.

### Anti-Pattern 4: Cross-Layer Leakage

After refactor, a molecule imports a page, or API directly calls a repo.
**Fix:** Move code to correct layer; adjust import paths.

### Anti-Pattern 5: "Rename Everything in One Commit"

Difficult to review; error-prone.
**Fix:** Perform renames in isolation.

### Anti-Pattern 6: Premature Optimisation

Refactor motivated by guesswork, not measurement.
**Fix:** Add metrics or profiling first.

### Anti-Pattern 7: Refactoring Without Approval

Executing refactors without presenting report to human.
**Fix:** Always generate report and await human selection.

### Anti-Pattern 8: Atomic Level Reimplementation

A higher-level component contains rendering/logic code that duplicates functionality belonging to a lower Atomic level instead of composing it.

**Examples:**

- Organism has `renderChart()` that parallels a molecule's functionality
- Template has inline layout logic that belongs in an organism
- Page has custom form handling that duplicates a molecule
- Molecule has primitive rendering that should be an atom

**Symptoms:**

- 30+ lines of rendering logic that parallels existing lower-level component
- Custom render functions accepting similar props to existing components
- Vague dismissals like "unique contextual requirements" without side-by-side comparison

**Fix:** Higher levels compose lower levels. Extract to correct architectural layer or use existing component with data mapping.

### Anti-Pattern 9: Duplication Dismissal Without Evidence

Concluding code is "not duplicated" or has "unique requirements" without performing actual side-by-side comparison.

**Fix:** Phase 2 requires side-by-side comparison for all potential duplication. If differences are only data mapping/formatting, it IS duplication.

### Anti-Pattern 10: Estimating Metrics Instead of Measuring

Reading code files and guessing complexity/function length instead of running `ruff check scripts/ tests/` to get actual values.

**Symptoms:**

- Report says "complexity ~3-5" or "function length ~45 lines" (estimates)
- No lint command was run before generating report
- Metrics in report don't match lint output

**Fix:** Always run `ruff check scripts/ tests/` FIRST. The lint output IS the metrics. Never estimate what can be measured.

### Anti-Pattern 11: Placeholder Comments Implying Incomplete Code

Leaving comments that imply work is unfinished instead of implementing completely or removing entirely.

**Examples:**

```markdown
// BAD: Implies there's more to do
export interface FingerprintRow {
  track_id: string;
  // Additional columns as defined in schema.sql
}

// BAD: Deferred implementation
interface Config {
  timeout: number;
  // TODO: add remaining configuration options
}

// BAD: External reference instead of implementation
type ApiResponse = {
  status: string;
  // See API docs for full response structure
}
```

**Symptoms:**

- Comments containing "Additional ... as defined in ..."
- Comments containing "TODO: add remaining ..."
- Comments containing "See ... for full ..."
- Interfaces/types with fewer properties than the source of truth

**Fix:** Read the source of truth (schema, API docs, etc.) and implement the complete definition. If properties are intentionally omitted, document why explicitly or use a Pick/Omit type.

---

## Common Rationalisations (FORBIDDEN)

| Human Says                              | Agent Must Respond                                                     |
| --------------------------------------- | ---------------------------------------------------------------------- |
| "Just clean it up"                      | "I must run lint first and provide measurable justification."          |
| "Skip the report, just fix it"          | "Human approval is mandatory. I must present the report first."        |
| "The complexity looks fine"             | "I must measure with lint, not estimate by reading code."              |
| "It's not duplicated, trust me"         | "I must perform side-by-side comparison before dismissing duplication."|
| "Do all the refactors at once"          | "I must make small, reversible steps with tests between each."         |
| "Tests are slow, skip them"             | "Tests verify behaviour is preserved. I cannot refactor without them." |

---

## Design Principles Reference

| Principle | Rule                                   | Violation                           |
| --------- | -------------------------------------- | ----------------------------------- |
| DRY       | One authoritative source per knowledge | Duplicated logic across files       |
| SRP       | One reason to change per module        | Mixed responsibilities              |
| OCP       | Extend without modifying               | Switch statements that grow         |
| KISS      | Simple over clever                     | Metaprogramming where loop suffices |
| YAGNI     | Build only what's needed now           | Premature abstraction               |
| LoD       | Talk only to immediate collaborators   | `a.b().c().d()` chains              |

---

## Approved Refactoring Patterns

### Structural

- Extract function
- Inline trivial abstractions
- Move logic into domain services
- Split large modules

### Readability

- Rename for clarity
- Simplify branching
- Replace magic numbers with constants

### Cohesion

- Group related logic
- Remove unrelated responsibilities

### Complexity Reduction

- Reduce nesting
- Break long functions
- Introduce early returns

### Duplication Removal

- Extract shared helper
- Consolidate test fixture factories

---

## Final Rule

```
MEASURE FIRST. REPORT SECOND. AWAIT APPROVAL. EXECUTE IN SMALL STEPS.
```

Never estimate what can be measured. Never execute without approval. Never make large changes in single commits.

No exceptions without human partner's permission.

---
**END OF DOCUMENT:** Total sections: 7 | Purpose: Improve code structure while preserving behaviour