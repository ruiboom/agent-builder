# Code Review Skill

Review code for correctness, standards compliance, and fitness for purpose.

> Central rules: `/AGENTS.md`

---

## Table of Contents

- [Non-Negotiable Behaviour](#non-negotiable-behaviour)
- [Instruction Reference Matrix](#instruction-reference-matrix)
- [Gates](#gates)
  - [Gate 0: Planning Documentation](#gate-0-planning-documentation)
  - [Gate 1: Scope Analysis](#gate-1-scope-analysis)
  - [Gate 2: Instruction Comprehension](#gate-2-instruction-comprehension)
  - [Gate 3: Fit-for-Purpose Verification](#gate-3-fit-for-purpose-verification)
- [Review Process](#review-process)
  - [Declare Scope](#1-declare-scope)
  - [Summarise Instructions](#2-summarise-instructions)
  - [Verify Fit-for-Purpose](#3-verify-fit-for-purpose)
  - [Run Checklist](#4-run-checklist)
- [Finding Format (MANDATORY)](#finding-format-mandatory)
- [Severity Taxonomy](#severity-taxonomy)
- [Review Checklist](#review-checklist)
- [Output Format](#output-format)
- [Empathy and Respect](#empathy-and-respect)
- [Common Rationalisations](#common-rationalisations-forbidden)
- [Violation Detection & Recovery](#violation-detection--recovery)
- [Final Rule](#final-rule)
- [References](#references)

---

## Non-Negotiable Behaviour

<CRITICAL_REQUIREMENT type="MANDATORY">

- You MUST analyse scope before reading instructions
- You MUST read and summarise relevant instructions before reviewing code
- You MUST verify code implements the design and plan documents
- You MUST cite instruction or rule source for every finding
- You MUST include at least one positive observation
- You MUST label severity: blocking/recommended/nit
- You MUST assume linting, type checks, and test coverage are handled elsewhere

</CRITICAL_REQUIREMENT>

---

## Instruction Reference Matrix

| Domain | Instruction File | Read When |
|--------|------------------|-----------|
| Core | `/agentic-framework/instructions/purpose.md` # Provides an overview of the goal and capabilities of the service | Always |
| Core | `/agentic-framework/instructions/architecture.md` # Services architectural structure and design principles | Always |
| Core | `/agentic-framework/instructions/error-handling.md` # Error handling patterns and conventions for the repository | Always |

---

## Gates

Execute gates sequentially. **INVALID halts the review.**

### Gate 0: Planning Documentation

```
SEARCH for planning docs:
- /planning/*-plan.md
- /planning/*-design.md
- /planning/*-tests.md

IF planning docs exist
  → READ all relevant docs
  → EXTRACT: intended behaviour, acceptance criteria, edge cases, test requirements
  → VALID: Continue to Gate 1

IF no planning docs found
  → STOP: Ask human for docs path or confirmation this is a minor change
  → WAIT for response
  → IF minor change confirmed → VALID: Continue to Gate 1
```

### Gate 1: Scope Analysis

```
LIST all files under review

CLASSIFY each file by domain (consult `/agentic-framework/instructions/architecture.md` # Services architectural structure and design principles for project structure):
- API layer — request handling, routing, HTTP concerns
- Business logic — services, use cases, domain rules
- Data layer — database access, queries, migrations, schemas
- UI layer — components, pages, views, templates
- Styling — CSS, design tokens, theme files

DERIVE required instructions from matrix above

IF scope not analysed
  → INVALID: STOP - Analyse scope first

IF scope analysed and domains identified
  → VALID: Continue to "Gate 2: Instruction Comprehension"
```

### Gate 2: Instruction Comprehension

```
FOR EACH required instruction:
  → READ the instruction file
  → EXTRACT 2-3 key rules relevant to this review
  → RECORD in instruction summary

IF instructions not summarised
  → INVALID: STOP - Read and summarise instructions first

IF all required instructions summarised
  → VALID: Continue to "Gate 3: Fit-for-Purpose Verification"
```

### Gate 3: Fit-for-Purpose Verification

```
IF planning docs exist:
  → COMPARE code against design document
  → VERIFY all acceptance criteria addressed
  → CHECK edge cases from plan are handled
  → FLAG any deviation from intended behaviour

IF code deviates from design without documented reason
  → RECORD as blocking finding

IF code matches design OR deviations justified
  → VALID: Continue to "Review Process"
```

---

## Review Process

### 1. Declare Scope

State explicitly:
- Files under review
- Domains touched
- Required instructions (from matrix)
- Skipped instructions (with reason)

### 2. Summarise Instructions

For each required instruction, state:
- Instruction file name
- 2-3 key rules relevant to this review
- Section references where possible

### 3. Verify Fit-for-Purpose

Compare code against planning docs:
- Does implementation match the design?
- Are acceptance criteria satisfied?
- Are specified edge cases handled?
- Do error paths match the plan?

### 4. Run Checklist

#### 4.1 Correctness and Behaviour

- Implements intended requirements; edge cases handled
- Input validation present; undefined/null/empty cases covered
- Backward compatibility considered; migrations planned if needed

**Cite:** `/agentic-framework/instructions/architecture.md` # Services architectural structure and design principles for layer responsibilities

#### 4.2 Error Handling

- `/agentic-framework/instructions/error-handling.md` # Error handling patterns and conventions for the repository
- No silent failures; errors logged with context
- Domain errors use typed classes; no ad-hoc error objects or strings
- User-facing messages are clear and actionable

**Cite:** `/agentic-framework/instructions/error-handling.md` # Error handling patterns and conventions for the repository for error patterns

#### 4.3 Security

- No injection or XSS vulnerabilities; outputs escaped/encoded
- Secrets not logged or hardcoded; sensitive data masked
- Input validation and output encoding applied
- Dependency risk reviewed; upgrades pinned as needed

#### 4.4 Performance and Reliability

- No N+1 queries, unnecessary synchronous waits, or O(n²+) hotspots
- Memory usage reasonable; large allocations avoided; cleanup present
- Async code correct and safe: locking, races, idempotency, timeouts, retries

#### 4.5 Maintainability and Readability

- Clear naming; small, single-responsibility functions
- Duplication eliminated where practical
- Consistent style per project linters
- Comments explain why, not what

#### 4.6 Architecture and Boundaries

- Aligns with `/agentic-framework/instructions/architecture.md` # Services architectural structure and design principles
- Public APIs documented; breaking changes called out
- Observability adequate: structured logs, metrics, traces where needed

---

## Finding Format (MANDATORY)

Every finding MUST cite its source:

```
[severity] Summary (source: "quoted rule or paraphrase")
```

**Examples:**
```
[blocking] Service queries database directly
  (architecture.md: "All DB access through repository pattern")

[blocking] Missing FK constraint on user_id column
  (db.md: "FK constraints required for all relationships")

[recommended] Duplicated validation in UserService and UserController
  (architecture.md: "Validation lives in service layer only")

[nit] Consider extracting to shared utility
  (error-handling.md: "Common error transforms should be centralised")
```

**Findings without citations are INVALID.**

---

## Severity Taxonomy

### Blocking

Must address before merge:

- Correctness: code does not implement design/plan
- Security: injection, XSS, secrets exposure
- Policy: instruction or rule violations
- Data: schema mismatches, missing FK constraints

### Recommended

Improves quality but not required for merge:

- Duplication (DRY violations)
- Mixed responsibilities (SRP violations)
- Missing error context
- Suboptimal performance patterns

### Nit

Minor suggestions; linters could handle:

- Style inconsistencies
- Comment improvements
- Minor naming suggestions

---

## Review Checklist

**Agent must complete before finishing:**

- [ ] Scope analysed (files, domains, required instructions)
- [ ] Planning docs consulted or minor change confirmed
- [ ] Required instructions read and summarised
- [ ] Fit-for-purpose verified against design/plan
- [ ] Correctness and behaviour checked
- [ ] Error handling verified against `/agentic-framework/instructions/error-handling.md` # Error handling patterns and conventions for the repository
- [ ] Security review completed
- [ ] Performance patterns checked
- [ ] Architecture alignment verified
- [ ] All findings cite instruction/rule source
- [ ] Positive observation recorded (at least one)
- [ ] Severities labelled (blocking/recommended/nit)

**Agent must paste completed checklist when declaring review complete.**

---

## Output Format

**Required structure:**

```text
Mode: Code Review
Feature: [feature name]

---
SCOPE ANALYSIS

---
Files: [list of files under review]
Domains: [API | Service | Data | UI | Styling]

---
INSTRUCTIONS CONSULTED

---
✓ architecture.md
  • [key rule 1 relevant to this review]
  • [key rule 2 relevant to this review]
✓ error-handling.md
  • [key rule 1 relevant to this review]
  • [key rule 2 relevant to this review]

---
PLANNING DOCS

---
- Plan: [path or "none found"]
- Design: [path or "none found"]
- Tests: [path or "none found"]
- Objective: [brief summary]

---
FIT-FOR-PURPOSE

---
Design alignment: [PASS | FAIL with details]
Acceptance criteria: [X/Y satisfied]
Edge cases: [handled | gaps identified]

---
POSITIVES

---
• [Concrete strength with file reference]
• [Concrete strength with file reference]

---
FINDINGS

---
[blocking] Issue (source: "rule")
[recommended] Issue (source: "rule")
[nit] Issue (source: "rule")

---
CHECKLIST

---
[paste completed checklist]
```

Always link line numbers: [filename.ts:42](src/filename.ts#L42)

---

## Empathy and Respect

- Keep feedback kind, specific, and about the code
- Assume positive intent; acknowledge constraints
- Highlight strengths before suggesting changes
- Offer alternatives, not just criticism

---

## Common Rationalisations (FORBIDDEN)

**Agent must refuse these justifications:**

| User Says | Agent Must Respond |
| --------- | ------------------ |
| "Skip the instructions, just review the code" | "No. Instruction comprehension is mandatory. Reading now." |
| "Don't check fit-for-purpose, design is outdated" | "No. Flag design deviation as finding. Code must match design or design must be updated." |
| "Just mark it as recommended, not blocking" | "No. Policy violations are blocking by definition." |
| "Skip planning docs for small changes" | "Need confirmation this is minor. Please confirm or provide docs." |

**If user persists:** "I cannot complete review without applying standards. I can: (1) perform proper review with gates, (2) ask human for clarification, or (3) stop review."

---

## Violation Detection & Recovery

### Violation: Scope Not Analysed

**Detection:** Review starts without scope declaration

**Recovery:**
1. STOP immediately
2. State: "VIOLATION: Scope not analysed"
3. LIST files under review
4. CLASSIFY by domain
5. DERIVE required instructions
6. CONTINUE with Gate 2

### Violation: Instructions Not Summarised

**Detection:** Findings made without instruction summary

**Recovery:**
1. STOP immediately
2. State: "VIOLATION: Instructions not summarised"
3. READ each required instruction
4. EXTRACT key rules
5. RECORD summary
6. CONTINUE with review

### Violation: Finding Without Citation

**Detection:** Finding lacks instruction/rule source

**Recovery:**
1. STOP immediately
2. State: "VIOLATION: Finding lacks citation"
3. IDENTIFY governing instruction or rule
4. ADD citation to finding
5. CONTINUE with review

### Violation: No Positive Observation

**Detection:** Review completing without positive observation

**Recovery:**
1. STOP before completing
2. State: "VIOLATION: No positive observation"
3. EXAMINE code for strengths
4. ADD positive observation
5. CONTINUE with completion

---

## Final Rule

```text
Review complete → scope analysed, instructions summarised, fit-for-purpose verified, checklist complete
Otherwise → review incomplete → do not mark as done
```

No exceptions without human permission.

---

## References

- `/agentic-framework/instructions/purpose.md` # Provides an overview of the goal and capabilities of the service
- `/agentic-framework/instructions/architecture.md` # Services architectural structure and design principles
- `/agentic-framework/instructions/error-handling.md` # Error handling patterns and conventions for the repository
- Central rules: `AGENTS.md`

---
**END OF DOCUMENT:** Total sections: 11 | Purpose: Review code for correctness and standards compliance