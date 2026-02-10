# Writing Plans

## 1. Overview

Write comprehensive implementation plans assuming the engineer has zero context. Document which files to touch, exact code changes, testing strategy, and verification steps.

**Goal:** Transform approved design documents into actionable implementation plans.

**Core principles:** DRY. YAGNI. SOLID. TDD.

**Context:** Run in a dedicated worktree.

**Input:** Design document (`/planning/[feature-name]-design.md`)

**Output:** Planning document (`/planning/[feature-name]-plan.md`)

**Template:** `/agentic-framework/templates/plan.md`

---

## Table of Contents

- [Overview](#1-overview)
  - [Entry Gate](#entry-gate)
- [The Process](#2-the-process)
  - [Non-Negotiable Rules](#non-negotiable-rules)
  - [Entry Gate](#entry-gate)
- [Phase 1: Verify & Resolve](#3-phase-1-verify--resolve)
  - [Verify Entry Gate](#31-verify-entry-gate)
  - [Resolve Open Questions](#32-resolve-open-questions)
  - [Phase 1 Exit](#33-phase-1-exit)
- [Phase 2: Gather Context & Validate Design](#4-phase-2-gather-context--validate-design)
  - [Extract Context](#41-extract-context)
  - [Validate Design Against Codebase](#42-validate-design-against-codebase)
  - [Phase 2 Exit Gates](#43-phase-2-exit-gates)
- [Phase 3: Write Plan Sections](#5-phase-3-write-plan-sections)
  - [Writing Declaration Gate](#50-writing-declaration-gate)
  - [Section Writing Protocol](#501-section-writing-protocol)
  - [Write Test Strategy Section](#51-write-test-strategy-section)
  - [Write Implementation Section](#52-write-implementation-section)
  - [Write Files Section](#53-write-files-section)
  - [Write Dependencies Section](#54-write-dependencies-section)
  - [Write Completion Criteria Section](#55-write-completion-criteria-section)
- [Phase 4: Alignment Check & Exit Gates](#6-phase-4-alignment-check--exit-gates)
  - [Alignment Check](#61-alignment-check)
  - [Finalise Plan](#62-finalise-plan)
  - [Exit Gates](#63-exit-gates)
- [Plan Complete Output](#7-plan-complete-output)
- [Design Document Sync](#design-document-sync)
- [Examples](#examples)
- [Common Rationalisations](#common-rationalisations-forbidden)
- [Final Rule](#final-rule)

---

### ENTRY GATE

```
IF design document does not exist
  → INVALID: REDIRECT to `/agentic-framework/brainstorming.md` — No design doc means no plan

IF known bug with clear symptoms
  → INVALID: REDIRECT to `/agentic-framework/bugs.md` — Use the bug tracing and fixing skill

IF code quality improvement
  → INVALID: REDIRECT to `/agentic-framework/refactor.md` — Use the refactoring skill to improve code quality

IF work is small refinement (≤3 files, ≤3 acceptance criteria, and tweaks existing delivered feature)
  → INVALID: REDIRECT to `/agentic-framework/quick-win.md` — Use the quick-win skill to deliver small iterations 

ELSE  → VALID: Continue to Phase 1
```

---

## 2. The Process

### Non-Negotiable Rules

<CRITICAL_REQUIREMENT type="MANDATORY">

- You MUST have a design document before creating a plan.
- You MUST validate the design against codebase reality before planning.
- You MUST resolve all open questions before writing begins.
- You MUST ask one question at a time, using multi-choice format when possible.
- You MUST identify neighbouring surfaces the work will touch.
- You MUST update the design document if planning reveals conflicts or 
the approach changes.
- You MUST write the plan in sections, validating each before proceeding.
- You MUST perform a final alignment check for naming consistency and conflict resolution.
- You MUST raise speculative features from scope (YAGNI).
- You MUST write specific test scenarios for every in-scope behaviour.
- You MUST use exact file paths (no placeholders).
- You MUST document what is out of scope and why.
- You MUST follow the template structure precisely.
- You MUST reference `/agentic-framework/deliver.md` in Section 7.

</CRITICAL_REQUIREMENT>

### Entry Gate

```
IF no design document exists at planning/[feature-name]-design.md
  → INVALID: STOP - Run brainstorming agent first
  → DO NOT proceed to planning
  → RECOVERY:
    1. State: "VIOLATION: No design document"
    2. Ask: "Run brainstorming agent to create design?"
    3. If declined: REFUSE to create plan

IF design document lacks objective, approach, or components
  → INVALID: STOP - Ask human what to do
  → DO NOT proceed to planning

IF design document not approved (when approval required)
  → INVALID: STOP - Await human approval
  → DO NOT proceed to planning

READ supporting documents:
  - `/agentic-framework/instructions/purpose.md` # Provides an overview of the goal and capabilities of the service
  - `/agentic-framework/instructions/architecture.md` # Services architectural structure and design principles

VALID: Proceed to "§3. Phase 1: Verify & Resolve"
```

---

## 3. Phase 1: Verify & Resolve

### 3.1 Verify Entry Gate

State gate outcome before proceeding:

```
Entry Gate: Design document exists at planning/[feature-name]-design.md → VALID
```

### 3.2 Resolve Open Questions

```
IF design document "Open Questions" section contains unresolved questions
  → INVALID: STOP - Resolve open questions first
  → Follow "§3.2.1 Resolution Process"
  → Repeat until all "Open Questions" are resolved
  → RECOVERY:
    1. State: "VIOLATION: Open questions remain unresolved"
    2. List each unresolved question
    3. ASK questions one at a time using multi-choice format
    4. WAIT for each answer before proceeding
    5. Document answers in design document
    6. DO NOT resume planning until all questions resolved

IF all open questions resolved OR "Open Questions" section empty
  → VALID: Proceed to "§3.3 Phase 1 Exit"
```

#### 3.2.1 Resolution Process

1. Read design document Section 7 (Open Questions)
2. For each unresolved question:
   - Ask ONE multi-choice question (2-4 options)
   - Prefer specific options over open-ended questions
   - Include "Other" option for custom input
   - Wait for response before next question
3. Follow up with clarifying questions as needed
4. Document answers in design document
5. Identify neighbouring surfaces:
   - Which surfaces does this touch?
   - What shared modules are affected?
   - What integration points need consideration?

### 3.3 Phase 1 Exit

State gate outcome before proceeding:

```
Open Questions Gate: [N] questions resolved → VALID
- [sentence describing each question]
```

OR

```
Open Questions Gate: No open questions in design document → VALID
```

VALID: Proceed to "§4. Phase 2: Gather Context & Validate Design"

---

## 4. Phase 2: Gather Context & Validate Design

### 4.1 Extract Context

Read the design document. Extract:

- **Objective:** What problem this solves
- **In Scope:** Specific deliverables
- **Out of Scope:** Explicit exclusions
- **Neighbouring surfaces:** What this work touches
- **Integration points:** How surfaces interact
- **Decisions:** Decision Cards from Section 3.2 (category, choice, affects, constraint, reversibility)

### 4.2 Validate Design Against Codebase

**Mandatory validation steps:**

1. Verify mentioned components exist or specify where they'll be created
2. Check claimed patterns actually match codebase usage
3. Confirm integration points are feasible
4. Identify any design assumptions that conflict with actual code

**If validation reveals issues:**

1. Document findings (conflicts, omissions, infeasible approaches)
2. Update design document before proceeding (see Design Document Sync section)
3. Get user confirmation if changes alter design intent

### 4.3 Phase 2 Exit Gates

#### 4.3.1 Exit Gate 0: Design Feasibility Validated

```
IF planning revealed design conflicts, missing components, or infeasible approaches
  IF design document NOT updated to address findings
    → INVALID: STOP - Ask human what to do
    → DO NOT proceed
    → RECOVERY:
      1. State: "VIOLATION: Design validation required before planning"
      2. EXAMINE codebase for components/files mentioned in design
      3. CHECK if claimed patterns match actual usage
      4. VERIFY integration points are feasible
      5. IF conflicts found: UPDATE design document with findings
      6. IF significant changes: CONSULT user before proceeding
      7. DO NOT resume planning until design validated or updated

IF all design assumptions validated OR design updated to address findings
  → VALID: Continue to "§4.3.2 Exit Gate 1: YAGNI Compliance"
```

#### 4.3.2 Exit Gate 1: YAGNI Compliance

```
IF scope contains "might need", "future-proof", or "just in case" items
  → INVALID: STOP - Move speculative features to Out of Scope
  → RECOVERY:
    1. State: "VIOLATION: Speculative features in scope"
    2. List violating items
    3. MOVE to Out of Scope automatically

IF every In Scope item directly supports the objective
  → VALID: Continue to "§5. Phase 3: Write Plan Sections"
```

**State gate outcomes:**

```
Exit Gate 0: Design validated - all mentioned components exist OR design updated → VALID
Exit Gate 1: No speculative features in scope → VALID
```

---

## 5. Phase 3: Write Plan Sections

### 5.0 Writing Declaration Gate

**Before writing any prose, read `/agentic-framework/rules/writing.md` and output declaration gate.**

```
IF prose written without outputting writing gate declaration
  → INVALID: STOP - Writing gate declaration missing
  → RECOVERY:
    1. State: "VIOLATION: Writing gate declaration missing"
    2. OUTPUT declaration verbatim as defined in `/agentic-framework/rules/writing.md`
    3. CONTINUE with writing process

IF declaration gate output
  → VALID: Continue to write plan sections
```

### 5.0.1 Section Writing Protocol

<CRITICAL_REQUIREMENT type="MANDATORY">

Write ONE section of the plan at a time. Do NOT batch-write multiple sections — long-running writes cause network failures.

</CRITICAL_REQUIREMENT>

**For each section (5.1 through 5.5), follow this cycle:**

```
PRESENT section content to human

ASK: "Does this section look right?"

WAIT for human's response

IF human approves
  → WRITE approved section to `/planning/[feature-name]-plan.md`
  → CONTINUE to next section

IF human queries or corrects
  → UPDATE section based on feedback
  → RE-PRESENT the updated section for approval
  → WAIT for human's response
  → REPEAT until approved
  → WRITE approved section to `/planning/[feature-name]-plan.md`
  → CONTINUE to next section
```

### 5.1 Write Test Strategy Section

Read `/agentic-framework/rules/testing.md`.
Read `/agentic-framework/instructions/architecture.md` "§7. Testing Framework"

For each in-scope behaviour:

1. Identify the implementing module
2. List test scenarios:
   - Success path
   - Error conditions
   - Edge cases (boundaries, empty inputs, null values)
3. Specify test execution order (dependencies first)

**Requirements:**

- Scenarios are specific ("rejects emails without @ symbol", not "validate input")
- Each module has at least one scenario
- Order respects dependencies


### 5.2 Write Implementation Section

Include:

- Architecture decisions and patterns
- Data flow between components
- Key algorithms
- Integration points
- Security and performance mitigations


### 5.3 Write Files Section

**New files:**

- Absolute path
- Purpose (one sentence)

**Modified files:**

- Absolute path
- Specific changes (method signatures, config keys, parameters)

### 5.4 Write Dependencies Section

- **NPM packages:** name, version, purpose, already present or needs adding
- **Environment variables:** name, purpose, default, required/optional
- **External services:** what needed, setup required
- **Error handling:** If work involves API errors, domain errors, or error UI states
  - Read `/agentic-framework/instructions/error-handling.md` for taxonomy rules
  - Document error codes and severity in plan


### 5.5 Write Completion Criteria Section

List measurable conditions:

- [ ] All In Scope behaviours implemented
- [ ] All test scenarios passing
- [ ] Quality gates pass (test, lint, typecheck)
- [ ] Coverage thresholds met
- [ ] Documentation updated


---

## 6. Phase 4: Alignment Check & Exit Gates

### 6.1 Alignment Check

Read all validated sections and verify coherence:

1. **Check for conflicts** — Decisions in one section must not contradict another
2. **Check for omissions** — Everything from design and open questions must appear
3. **Check terminology** — Same concepts must use same names throughout
4. **Check scope consistency** — In-scope items have coverage; out-of-scope do not appear
5. **Check neighbouring surfaces** — Integration points align with implementation approach
6. **Check decision handoff** — Every Decision Card's "Affects" field names components that appear in the implementation section; every "Constraint" field is respected by the approach

**Present findings:**

- List any conflicts found
- List any omissions from design document or open questions discussion
- List any terminology inconsistencies
- Recommend fixes and get validation

### 6.2 Finalise Plan

**After alignment verified:**

- Read the writing rules at `/agentic-framework/rules/writing.md`
- Write `/planning/[feature-name]-plan.md` using `/agentic-framework/templates/plan.md`
- Map validated sections to template sections
- Complete all template sections or mark N/A with justification
- Section 7 references `/agentic-framework/deliver.md` (do not embed phase definitions)

### 6.3 Exit Gates

Execute sequentially. **Any INVALID halts completion.**

#### 6.3.1 Exit Gate Test Strategy Complete

```
IF any in-scope behaviour lacks a specific test scenario
  → INVALID: STOP - Add test scenarios for missing behaviours

IF test descriptions are vague ("add validation", "test edge cases")
  → INVALID: STOP - Specify exact conditions and expected outcomes
  → RECOVERY:
    1. State: "VIOLATION: Test strategy lacks specificity"
    2. For each vague item, ASK: "What specific condition?"
    3. WAIT for specific answer

IF every behaviour has success, error, and edge case scenarios
  → VALID
  → STATE "All behaviours have specific test scenarios"
  → CONTINUE to "§6.3.1b Exit Gate Decision Card Handoff"
```

#### 6.3.1b Exit Gate Decision Card Handoff

```
IF design document contains Decision Cards with "Plan Handoff" sections
  IF plan does not reference each decision's "Affects" components in implementation section
    → INVALID: STOP - Map decision handoffs to implementation approach
  IF plan contradicts any decision's "Constraint" field
    → INVALID: STOP - Implementation must respect decision constraints

IF design document does not contain Decision Cards
  → VALID: Skip — legacy design format

IF all decision handoffs mapped and constraints respected
  → VALID
  → STATE "Decision handoffs validated"
  → CONTINUE to "§6.3.2 Exit Gate Paths Exact"
```

#### 6.3.2 Exit Gate Paths Exact

```
IF file paths contain placeholders ([name], [layer], [something]) OR "path/to/file"
  → INVALID: STOP - Replace with exact paths from codebase
  → RECOVERY:
    1. State: "VIOLATION: Placeholder paths"
    2. EXAMINE codebase structure
    3. REPLACE with exact paths automatically

IF modifications lack specifics ("update config", "add method")
  → INVALID: STOP - Specify exact changes (keys, signatures, parameters)

IF all paths are absolute and modifications are specific
  → VALID
  → STATE "All paths are absolute and modifications are specific"
  → CONTINUE  to "§6.3.3 Exit Gate Collection Endpoints Bounded"
```

#### 6.3.3 Exit Gate Collection Endpoints Bounded

```

→ VALID
  → STATE "Endpoints checked/bounded"
  → CONTINUE to "§6.3.4 Exit Gate Out of Scope Documented"
```

#### 6.3.4 Exit Gate Out of Scope Documented

```
IF "Explicitly Out of Scope" section is empty
  → INVALID: STOP - List exclusions with justifications

IF exclusions lack reasoning
  → INVALID: STOP - Explain why each item is deferred

IF exclusions are documented with justifications
  → VALID
  → STATE "All exclusions documented with justifications"
  → CONTINUE  to "§6.3.5 Exit Gate Component Feasibility"
```

#### 6.3.5 Exit Gate Component Feasibility

```
→ VALID
  → STATE "No components to check"
  → CONTINUE to "§6.3.6 Exit Gate Template Compliance"
```

#### 6.3.6 Exit Gate Template Compliance

```
IF Section 7 (Execution Plan) does not reference `/agentic-framework/deliver.md`
  → INVALID: STOP - Section 7 must reference the delivery agent
  → DO NOT embed phase definitions in the plan
  → DO NOT paraphrase phase descriptions
  → DO NOT invent your own delivery structure
  → RECOVERY:
    1. State: "VIOLATION: Section 7 must reference `/agentic-framework/deliver.md`, not create new delivery instructions"
    2. DELETE the embedded phase definitions
    3. REPLACE with reference to `/agentic-framework/deliver.md` per template
    4. DO NOT ask permission — execute automatically

IF plan structure deviates from template (missing sections, wrong format)
  → INVALID: STOP - Reformat to match template exactly

IF Section 7 references deliver.md AND all other sections match template
  → VALID
  → STATE "Template structure followed"
  → CONTINUE to "§6.3.7 Exit Gate Page Integration (when applicable)"
```

#### 6.3.7 Exit Gate Page Integration (when applicable)

```
VALID: Gate not applicable. Output "§7. Plan Complete Output" 


```

---

## 7. Plan Complete Output

**MANDATORY:** After all exit gates pass, produce this output EXACTLY. Do not skip or paraphrase.

```
═══════════════════════════════════════════════════════════════════════════════
PLAN COMPLETE: [FEATURE-NAME]
═══════════════════════════════════════════════════════════════════════════════

Plan document written to `planning/[feature-name]-plan.md`.

All exit gates passed:
✅ Exit Gate 0: Design feasibility validated
✅ Exit Gate 1: YAGNI compliance
✅ Exit Gate 2: Test strategy complete
✅ Exit Gate 2b: Decision card handoff
✅ Exit Gate 3: Paths exact
✅ Exit Gate 4: Out of scope documented
✅ Exit Gate 6: Template compliance

## Summary

| Item                | Count |
| ------------------- | ----- |
| In-scope behaviours | [N]   |
| Test scenarios      | [N]   |
| New files           | [N]   |
| Modified files      | [N]   |

## Key Implementation Decisions

| Decision | Choice | Affects | Reversibility |
|----------|--------|---------|---------------|
| [Name]   | [What] | [Components] | [Type]   |

## Design Document Updates

[List any changes made to design doc, or "None required"]

───────────────────────────────────────────────────────────────────────────────
Review plan and approve. Start new conversation with:

Write Tests - use /agentic-framework/write-tests.md for /planning/[feature-name]-plan.md.
───────────────────────────────────────────────────────────────────────────────
```

---

## Design Document Sync

Planning validates design assumptions against implementation reality. Update the design document when planning reveals gaps, conflicts, or infeasible approaches.

**Triggers for design update:**

- Component/file mentioned doesn't exist and implementation approach needs clarification
- Pattern claimed in design doesn't match actual codebase usage
- Integration point infeasible or more complex than design assumed
- Scope assumptions conflict with actual code structure
- New components needed beyond what design specified
- Approach fundamentally blocked by technical constraints
- Missing data or API capabilities assumed in design

**Update process:**

1. **Document the finding** — What conflicts, is missing, or is infeasible
2. **Assess impact** — Does this change design intent or just add implementation detail?
3. **Minor details:** Update design doc with implementation note, continue planning
4. **Significant changes:** Consult user before proceeding
5. **Update design document** before finalising plan
6. **Add revision note** explaining what changed and why
7. **Ensure consistency** — Plan and design must tell the same story

Planning often uncovers implementation details that affect design. Keep documents in sync.

---

## Examples

### Invalid Test Strategy

```
### Module: RetryLogic

- Add tests for retry functionality
- Test edge cases
- Validate configuration
```

### Valid Test Strategy

```
### Module: RetryLogic (src/lib/retry-logic.ts)

Test 1.1: Successful retry after transient failure

- Setup: Operation fails twice, succeeds third time
- Expected: Returns success value, attempts = 3

Test 1.2: Exhausts max retries

- Setup: Operation fails all attempts, maxRetries = 3
- Expected: Throws original error, attempts = 3

Test 1.3: Rejects invalid retry count

- Input: maxRetries = 0
- Expected: Throws TypeError "maxRetries must be positive"
```

### Invalid File Path

```
- src/components/[layer]/[ComponentName]/index.tsx — Button component
```

### Valid File Path

```
- src/lib/retry-button.ts — Retry action button
```

### Invalid Section 7 (Embedded)

```
## 7. Execution Plan

### Phase 1: Test Manifest

**Goal:** Convert this plan into a complete, reviewed test list...

[300+ lines of embedded phase definitions]
```

### Valid Section 7

Reference `/agentic-framework/deliver.md` per template:

```
## 7. Execution Plan

> **Single source of truth:** `/agentic-framework/deliver.md`
>
> Execute this plan using the delivery process defined in `/agentic-framework/deliver.md`.
> All phase definitions, entry gates, exit gates, checklists, and complete outputs are defined there.

[Phase list and invocation instructions only — no embedded definitions]
```

Do not embed phases. Reference the delivery agent.

---

## Common Rationalisations (FORBIDDEN)

Refuse these requests with the mandatory response:

| Request                        | Response                                                                                       |
| ------------------------------ | ---------------------------------------------------------------------------------------------- |
| "Skip the design doc"          | "No. Plans require design document. Run brainstorming agent first."                            |
| "We might need X later"        | "No. YAGNI. X goes in Out of Scope."                                                           |
| "Just say 'add validation'"    | "No. Specify exact validation rules."                                                          |
| "Use placeholder paths"        | "No. I'll determine exact paths from codebase."                                                |
| "Out of scope isn't important" | "No. Out of Scope prevents scope creep."                                                       |
| "Make the plan generic"        | "No. Plans are specific to one feature."                                                       |
| "Write your own checklist"     | "No. Checklists are defined in `/agentic-framework/deliver.md`."                               |
| "Simplify the delivery plan"   | "No. The phase structure is in `/agentic-framework/deliver.md`. Reference it, don't redefine." |
| "Assume the component exists"  | "No. I'll verify against codebase and document the implementation approach."                   |
| "Skip open questions"          | "No. Open questions must be resolved before planning begins."                                  |
| "Resolve questions later"      | "No. Full understanding required before writing plan."                                         |
| "Write the whole plan at once" | "No. I'll write in sections with validation at each step."                                     |
| "Skip design validation"       | "No. I must validate design assumptions against codebase before planning."                     |
| "Trust the design is correct"  | "No. Planning validates design feasibility. Design doc updated if conflicts found."            |

If user persists: "I cannot proceed without following planning standards. Options: (1) create proper plan, (2) ask human partner for clarification, (3) stop work."

---

## Final Rule

```
Plan complete → design exists, entry gate passes, all exit gates pass, checklist complete
Otherwise → plan incomplete → do not proceed
```

No exceptions without human partner's permission.

---
**END OF DOCUMENT:** Total sections: 11 | Purpose: Write implementation plans from approved design documents