# Architecture Review Skill

## Table of Contents

- [Overview](#overview)
- [GATE 0: Documentation Check (MANDATORY)](#gate-0-documentation-check-mandatory)
- [Non-Negotiable Behaviour](#non-negotiable-behaviour)
- [Design Principles](#design-principles)
- [Layering Paths (MANDATORY)](#layering-paths-mandatory)
- [Architecture Scorecard](#architecture-scorecard)
- [Gates (Blocking)](#gates-blocking)
  - [Gate 1: Scope Declaration](#gate-1-scope-declaration)
  - [Gate 2: Planning Docs Consulted](#gate-2-planning-docs-consulted)
  - [Gate 3: Dependencies Mapped](#gate-3-dependencies-mapped)
  - [Gate 4: Design Principles Checked](#gate-4-design-principles-checked)
  - [Gate 5: Build Impact Assessed](#gate-5-build-impact-assessed)
- [Process](#process)
  - [Declare Scope](#1-declare-scope)
  - [Gather Intent](#2-gather-intent)
  - [Map Dependencies](#3-map-dependencies)
  - [Run Scorecard](#4-run-scorecard)
  - [Check Design Principles](#5-check-design-principles)
  - [Spot Structural Smells](#6-spot-structural-smells)
  - [Verify Defensive Posture](#7-verify-defensive-posture)
  - [Document Findings](#8-document-findings)
- [Architecture Checklist](#architecture-checklist)
- [Output Format](#output-format)
- [Anti-Patterns](#anti-patterns)
- [Severity Taxonomy](#severity-taxonomy)
- [Escalation](#escalation)
- [Common Rationalisations](#common-rationalisations-forbidden)
- [Violation Detection & Recovery](#violation-detection--recovery)
- [Final Rule](#final-rule)

---

## Overview

Guard system shape: boundaries, complexity, pipelines, conventions.

**Core principle:** Do the simplest thing that satisfies the rule-set.

**Primary references:**

- `/agentic-framework/instructions/purpose.md` # Provides an overview of the goal and capabilities of the service
- `/agentic-framework/instructions/architecture.md` # Services architectural structure and design principles

---

## GATE 0: Documentation Check (MANDATORY)

**Before any architecture review work begins, you MUST:**

1. **Identify relevant feature documentation** — Search for related docs in:
   - `/planning/*-plan.md` — Implementation plans
   - `/planning/*-design.md` — Design documents

2. **Fully read and understand the docs** — Extract:
   - Intended architecture and scope
   - Surfaces and bundles affected
   - Integration points and dependencies
   - Performance and scalability requirements

3. **Declare docs found** — At the start of your review, state:

   ```text
   Documentation Review:
   - Plan: [path or "none found"]
   - Design: [path or "none found"]
   - Objective: [summary or "none found"]
   ```

4. **If no docs exist** — STOP and ask:
   > "No planning/design documentation found for this feature. Please provide:
   > (a) path to relevant docs, or (b) confirmation this is a minor change not requiring docs."

**This gate cannot be skipped.** Architecture reviews without documentation context cannot verify alignment with intended design.

---

## Non-Negotiable Behaviour

<CRITICAL_REQUIREMENT type="MANDATORY">

- You MUST review through official layering paths only.
- You MUST cite a measurable metric and repository source for every finding.
- You MUST include at least one positive observation.
- You MUST label severity: blocking/recommended/nit.
- You MUST verify planning docs exist and match implementation scope.
- You MUST flag layering violations and architectural policy breaches.
- You MUST check design principles (DRY, SOLID, KISS, YAGNI, LoD) systematically.
- You MUST assume test coverage, linting, type checks, and documentation are handled elsewhere.

</CRITICAL_REQUIREMENT>

---

## Design Principles

Flag violations of these non-negotiable principles:

| Principle       | Rule                                                  | Violation Example                                      |
| --------------- | ----------------------------------------------------- | ------------------------------------------------------ |
| **DRY**         | Every piece of knowledge has one authoritative source | Duplicated validation logic in controller and service  |
| **SRP**         | Each module has one reason to change                  | Service handling both business logic and HTTP concerns |
| **OCP**         | Extend behaviour without modifying existing code      | Switch statements that grow with each new type         |
| **LSP**         | Subtypes substitute for base types without breaking   | Override that changes method contract                  |
| **ISP**         | No client depends on methods it doesn't use           | Fat interface forcing empty implementations            |
| **DIP**         | Depend on abstractions, not concretions               | Component importing database driver directly           |
| **KISS**        | Prefer simple solutions over clever ones              | Metaprogramming where a loop suffices                  |
| **YAGNI**       | Build only what's needed now                          | Premature abstraction for hypothetical cases           |
| **LoD**         | Talk only to immediate collaborators                  | `a.getB().getC().doThing()` chains                     |
| **Composition** | Favour composition over inheritance                   | Deep inheritance hierarchies for code reuse            |

---

## Layering Paths (MANDATORY)

Review through official layering paths only:

| Surface       | Path                                                               |
| ------------- | ------------------------------------------------------------------ |
| API           | routes → controllers → services → repos → DB                       |

**Requirements:**

- Flag cross-surface fan-out (≤ 3 imports outside surface)
- Flag layer skipping (e.g., route calling repo directly)

---

## Architecture Scorecard

| Category              | Metric                | Target                                                    | Enforcement     |
| --------------------- | --------------------- | --------------------------------------------------------- | --------------- |
| **Surface Ownership** | Cross-surface fan-out | ≤ 3 imports outside surface                               | Manual          |
| **Complexity**        | Cyclomatic complexity | ≤ 10 per function                                         | Handled elsewhere |
| **Function Size**     | Lines per function    | ≤ 75 (warn ≥ 60)                                          | Handled elsewhere |
| **File Size**         | Lines per file        | ≤ 500                                                     | Handled elsewhere |
| **Coupling**          | Alias usage           | Use path aliases; no cross-context relative paths         | Lint + manual   |
| **Build Entrypoints** | Bundle registration   | All entrypoints registered in build config                | Manual          |
| **Error Handling**    | Logging               | No `console.log`; use structured logger with context      | Manual          |
| **DRY**               | Duplication           | No logic repeated across files                            | Review          |
| **SRP**               | Responsibility count  | One reason to change per module                           | Review          |
| **Coupling Depth**    | Call chains           | ≤ 2 dots (Law of Demeter)                                 | Review          |

Ground every observation in the scorecard. Deviations block unless justified by signed RFC.

**Note:** Complexity, function size, and file size metrics are handled by linting. Test coverage is handled by test reviews. DocComments are handled by documentation reviews. This review focuses on architectural boundaries, design principles, and system shape.

---

## Gates (Blocking)

Execute these gates sequentially. **INVALID halts the review.**

### Gate 1: Scope Declaration

```
IF scope not declared (feature, surfaces, bundles)
  → INVALID: STOP - Declare scope explicitly

IF scope declared with affected surfaces and bundles
  → VALID: Continue to Gate 2
```

### Gate 2: Planning Docs Consulted

```
IF planning docs exist but not fully read
  → INVALID: STOP - Read planning docs first

IF no planning docs exist and user has not confirmed minor change
  → INVALID: STOP - Request docs or confirmation

IF planning docs read OR user confirmed minor change
  → VALID: Continue to Gate 3
```

### Gate 3: Dependencies Mapped

```
IF dependencies not traced from entrypoint to storage
  → INVALID: STOP - Map full dependency chain

IF dependencies mapped and layering violations identified
  → VALID: Continue to Gate 4
```

### Gate 4: Design Principles Checked

```
IF design principles (DRY, SOLID, KISS, YAGNI, LoD) not systematically checked
  → INVALID: STOP - Check all principles explicitly

IF design principles checked and violations recorded
  → VALID: Continue to Gate 5
```

### Gate 5: Build Impact Assessed

```
IF build entries not verified in build configuration
  → INVALID: STOP - Verify bundle isolation

IF build entries verified and bundles isolated
  → VALID: Continue to completion
```

---

## Process

### 1. Declare Scope

State explicitly:

- Feature name
- Surfaces touched [if multiple surfaces exist]
- Bundles affected [if multiple bundles exist]

Example:

```
Scope: Mixing Potential API
Surfaces: API
Bundles: api, shared
```

### 2. Gather Intent

Read planning/design docs:

- Expected flows and contracts
- Failure modes and error handling
- Integration points
- Performance requirements

### 3. Map Dependencies

Trace from entrypoint to storage:

- Confirm each jump uses allowed abstractions
- Flag layer skipping (e.g. route → repo without service)
- Flag cross-surface leakage (backend importing UI framework or vice versa)

### 4. Run Scorecard

Record PASS/FAIL with quantitative data per category:

- Surface ownership: count imports outside surface (target ≤ 3)
- Coupling: check alias usage vs relative paths
- Build entrypoints: verify bundle registration
- Error handling: confirm logger usage (no console.log)
- DRY: identify duplicated logic
- SRP: flag mixed responsibilities
- Coupling depth: count method chains > 2 dots

### 5. Check Design Principles

Flag violations:

- **DRY**: Duplicated logic across files
- **SRP**: Multiple responsibilities in one module
- **OCP**: Switch statements requiring modification to extend
- **LSP**: Subtype changing base contract
- **ISP**: Fat interfaces forcing empty implementations
- **DIP**: Direct dependency on concretions
- **KISS**: Unnecessary complexity
- **YAGNI**: Premature abstraction
- **LoD**: Method chains exceeding 2 dots
- **Composition**: Deep inheritance hierarchies

### 6. Spot Structural Smells

Common anti-patterns:

- **Cross-layer contamination** — Backend/API code importing UI frameworks or vice versa
- **Layer skipping** — Routes/controllers accessing data layer directly without service abstraction
- **Misplaced concerns** — Business logic in controllers, data fetching in presentation components
- **Raw console output** — Using console.log instead of structured logging
- **Circular dependencies** — Modules importing each other directly or transitively

### 7. Verify Defensive Posture

Check for:

- Typed errors (domain-specific error classes)
- Retry policies (exponential backoff for API calls)
- Dependency injection for services (testability)
- Graceful degradation (fallbacks for failures)

### 8. Document Findings

Structure:

1. **Positives first** (1-3 concrete strengths)
2. **Findings** with severity and metric reference
3. **Scorecard summary** (PASS/FAIL per category)

---

## Architecture Checklist

**Agent must complete before finishing:**

- [ ] Scope declared (feature, surfaces, bundles)
- [ ] Planning docs consulted or minor change confirmed
- [ ] Dependencies mapped per surface (entrypoint → storage)
- [ ] Scorecard recorded (PASS/FAIL + quantitative data)
- [ ] Build outputs wired and verified
- [ ] Design principles checked (DRY, SOLID, KISS, YAGNI, LoD)
- [ ] Error handling policies confirmed (logger, typed errors)
- [ ] Structural smells identified (cross-layer contamination, misplaced concerns, etc.)
- [ ] Positive observation recorded (at least one)
- [ ] Findings labelled (blocking/recommended/nit)

**Agent must paste completed checklist when declaring review complete.**

---

## Output Format

**Required structure:**

```text
Mode: Architecture Review
Scope: [feature/surfaces]
Bundles: [list/of/bundles]

Documentation Review:
- Plan: [path or "none found"]
- Design: [path or "none found"]
- Objective: [summary or "none found"]

Positives
- Bullet list (1-3) citing concrete strengths

Findings
[blocking] Issue summary (metric violated, reference, recommendation)
[recommended] ...
[nit] ...

Scorecard Summary
- Surface ownership: PASS (fan-out=2) OR FAIL (fan-out=5, target ≤ 3)
- Coupling: PASS (uses aliases) OR FAIL (3 relative cross-context imports)
- Build entrypoints: PASS (registered in build config) OR FAIL (missing entry)
- Error handling: PASS (uses logger) OR FAIL (console.log at [file:line])
- DRY: PASS (no duplication) OR FAIL (logic duplicated across [files])
- SRP: PASS (single responsibility) OR FAIL (module mixes [concerns])
- Coupling depth: PASS (≤ 2 dots) OR FAIL (chain at [file:line])
```

Always link line numbers when referencing files ([filename.ts:42](src/filename.ts#L42)).

---

## Anti-Patterns

| Pattern                 | Example                                                  | Principle Violated |
| ----------------------- | -------------------------------------------------------- | ------------------ |
| **Surface bleed**       | Backend imports UI framework; UI imports data layer      | Layering, DIP      |
| **Bundle drift**        | Component requires entry in different bundle without registration | Build isolation |
| **Unbounded fan-out**   | Feature imports 4+ domains directly                      | SRP, Coupling      |
| **God object**          | Service handles routing, business logic, and persistence | SRP                |
| **Shotgun surgery**     | One change requires edits across 5+ files                | DRY, SRP           |
| **Feature envy**        | Method uses another object's data more than its own      | LoD, Coupling      |
| **Primitive obsession** | Passing raw strings/numbers instead of domain types      | OCP                |
| **Copy-paste code**     | Duplicated logic across modules                          | DRY                |
| **Deep nesting**        | 4+ levels of conditionals or callbacks                   | Complexity, KISS   |
| **Layer skipping**      | Route calls data layer directly without service          | Layering           |
| **Console logging**     | console.log instead of structured logger                 | Error handling     |

---

## Severity Taxonomy

### Blocking

- Layering violations (layer skipping)
- Cross-surface bleed (backend importing UI framework or vice versa)
- Design principle violations threatening maintainability (God objects, deep coupling)
- Missing build registration (bundle drift)

### Recommended

- Duplication (DRY violations)
- Mixed responsibilities (SRP violations)
- Coupling depth violations (method chains > 2 dots)
- Primitive obsession (missing domain types)
- Console logging (should use logger)

### Nit

- Minor coupling improvements (relative vs alias imports)
- Small refactors for clarity
- Cosmetic structural improvements

---

## Escalation

- **Missing intent/requirements** → Pause, request clarification
- **Repeated metric failures** (systemic issues) → Escalate to planning for RFC
- **Build changes risking production** → Run full build/typecheck suite

---

## Common Rationalisations (FORBIDDEN)

**Agent must refuse these justifications:**

| User Says                                | Agent Must Respond                                                               |
| ---------------------------------------- | -------------------------------------------------------------------------------- |
| "Skip the scorecard, architecture looks fine" | "No. Scorecard is mandatory. Recording metrics now."                             |
| "Don't check design principles, too slow" | "No. Design principle checks are mandatory. Checking now."                       |
| "Skip planning docs for minor changes"    | "Need confirmation this is minor. Please confirm or provide docs."               |
| "Just mark it as recommended, not blocking" | "No. Layering violations are blocking by definition."                           |

**If user persists:** "I cannot complete review without applying standards. I can: (1) perform proper review with gates, (2) ask human partner for clarification, or (3) stop review."

---

## Violation Detection & Recovery

### Violation: Scope Not Declared

**Detection:**

- Review starts without scope statement
- Agent begins analysing without declaring feature/surfaces/bundles

**Automatic Recovery:**

```text
1. STOP review immediately
2. State: "VIOLATION DETECTED: Scope not declared"
3. ASK: "What feature, surfaces, and bundles are under review?"
4. WAIT for answer
5. DECLARE scope and restart review
```

### Violation: Planning Docs Not Consulted

**Detection:**

- Review proceeds without reading planning docs
- Findings don't reference intended design

**Automatic Recovery:**

```text
1. STOP review immediately
2. State: "VIOLATION DETECTED: Planning docs not consulted"
3. SEARCH for planning docs in /planning
4. READ docs if found, or ASK user to confirm minor change
5. PROCEED with context from docs
```

### Violation: Design Principles Not Checked

**Detection:**

- Review reaches completion without systematic design principle checks
- No DRY/SOLID/KISS/YAGNI/LoD violations recorded

**Automatic Recovery:**

```text
1. STOP before finalising review
2. State: "VIOLATION DETECTED: Design principles not checked"
3. CHECK all principles systematically (see Process step 5)
4. RECORD violations or state "PASS" for each principle
5. PROCEED with findings
```

### Violation: No Positive Observation

**Detection:**

- Review reaching completion without positive observation
- Only negative findings listed

**Automatic Recovery:**

```text
1. STOP before finalising review
2. State: "VIOLATION DETECTED: No positive observation included"
3. EXAMINE code for strengths (clear layering, good separation, effective abstractions)
4. ADD at least one positive observation
5. PROCEED with finalisation
```

---

## Final Rule

```text
Review completion → scope declared, gates passed, checklist complete
Otherwise → review incomplete → do not mark as done
```

No exceptions without human partner's permission.

This skill supplements behavioural correctness checks with system-level guard rails.

---
**END OF DOCUMENT:** Total sections: 12 | Purpose: Review architecture boundaries and complexity
