# Write Design Document from Brainstorming Decisions

## Overview

Transforms validated brainstorming decisions into a structured design document.

**Prerequisites:**
- Completed brainstorming with validated decisions in `/planning/[feature-name]-decisions.md`
- All conflicts resolved in decisions document

**Output:**
- `/planning/[feature-name]-design.md` — Final design document following template structure

**Template:**
- `/agentic-framework/templates/design.md` — Design document structure

---

## Table of Contents

- [Overview](#overview)
- [Non-Negotiable Rules](#non-negotiable-rules)
- [Entry Gate](#entry-gate)
- [Phase 1 - Write Design Document](#1-phase-1---write-design-document)
  - [Write Design](#11-write-design)
  - [Exit Gate — Write Design](#12-exit-gate--write-design)
- [Phase 2 - Alignment Check](#2-phase-2---alignment-check)
  - [Verify Design Coherence](#21-verify-design-coherence)
  - [Present Findings](#22-present-findings)
- [Phase 3 - Output to Human](#3-phase-3---output-to-human)
  - [Design Complete Output](#31-design-complete-output)
- [What NOT to Do](#what-not-to-do)

---

## Non-Negotiable Rules

<CRITICAL_REQUIREMENT type="MANDATORY">

⚠️ FILE PATH CRITICAL ⚠️

You are writing to: `/planning/[feature-name]-design.md` (DESIGN FILE)
You are NOT writing to: `/planning/[feature-name]-decisions.md` (decisions file - already complete)

- You MUST write ONE section at a time — batch writes cause network failures
- You MUST follow the design template EXACTLY
- You MUST map decisions.md content to design.md sections
- You MUST use UK English spelling throughout

</CRITICAL_REQUIREMENT>

---

### ENTRY GATE

```
IF decisions document does not exist at `/planning/[feature-name]-decisions.md`
  → INVALID: STOP - Run brainstorming skill first

IF decisions document has unresolved conflicts or omissions
  → INVALID: STOP - Complete brainstorming alignment check first

IF not read ALL of `/agentic-framework/rules/writing.md`
  → INVALID: STOP - Read writing rules before proceeding

READ: `/planning/[feature-name]-decisions.md` (input - your source material)
READ: `/agentic-framework/templates/design.md` (template - your structure)

VALID: Continue to Phase 1
```

---

## 1. Phase 1 - Write Design Document

### 1.1 Write Design

⚠️ TARGET FILE: `/planning/[feature-name]-design.md` ⚠️

Write the design document adhering to the design template:
   - Map decisions from decisions.md to template sections
   - Use the design template EXACTLY - no deviations, additions, or omissions
   - Format decisions in Section 3.2 as Decision Cards: Category, Choice, Rationale, Rejected, Plan Hand-off
   - Complete all sections or mark N/A with justification

<CRITICAL_REQUIREMENT type="MANDATORY">

Write ONE section of the design document at a time. Do NOT batch-write the entire document in a single step — long-running writes cause network failures.

</CRITICAL_REQUIREMENT>

**For each section of the design template, follow this cycle:**

```
PRESENT section to human

ASK: "Does this section look right?"

WAIT for human's response

IF human approves
  → WRITE approved section to `/planning/[feature-name]-design.md`
  → CONTINUE to next section

IF human queries or corrects
  → UPDATE section based on feedback
  → RE-PRESENT the updated section for approval
  → WAIT for human's response
  → REPEAT until approved
  → WRITE approved section to `/planning/[feature-name]-design.md`
  → CONTINUE to next section
```

### 1.2 Exit Gate — Write Design

```
IF Design document has missing sections, placeholders, or TODO's
  → INVALID: make sure all sections have the correct content

If Design document sections contain conflicts
  → INVALID: make sure all conflicts are resolved

If Design document omits any important context from brainstorming discussion
  → INVALID: make sure all content is included

If Design document does not adhere to the design template EXACTLY
  → INVALID: make sure it follows the template exactly

If Design document does not adhere to the writing rules - `/agentic-framework/rules/writing.md`
  → INVALID: make sure it follows the writing rules

VALID → proceed to "§2. Phase 2 - Alignment Check"
```

---

## 2. Phase 2 - Alignment Check

### 2.1 Verify Design Coherence

**Read the complete design document and verify coherence:**

Human clarifications during "Phase 1" can introduce conflicts between sections. This check catches them before the design is finalised.

1. **Check for conflicts** — Decisions in one section must not contradict another
2. **Check for omissions** — Everything agreed in brainstorming and captured in the decisions file must appear in the design document
3. **Check terminology** — Same concepts must use same names throughout
4. **Check scope consistency** — In-scope items have coverage; out-of-scope items are only described in "out of scope"

### 2.2 Present Findings

IF ANY issues found:
   → LIST any conflicts found
   → LIST any omissions from decisions file or brainstorming discussion
   → LIST any terminology inconsistencies
   → RECOMMEND fixes
   → WAIT for human's response

   IF human asks questions:
      → ANSWER question
      → RE-PRESENT current issues with updated understanding

   IF human says fix:
      → RESOLVE issues in the design document
      → VALID: proceed to "§3. Phase 3 - Output to Human"

IF NO issues found:
   → VALID: proceed to "§3. Phase 3 - Output to Human"

---

## 3. Phase 3 - Output to Human

### 3.1 Design Complete Output

**MANDATORY:** Produce this output EXACTLY. Do not skip or paraphrase.

```
---
                        DESIGN COMPLETE: [FEATURE-NAME]

---

Documents created:
- `planning/[feature-name]-decisions.md` — Brainstorming decisions
- `planning/[feature-name]-design.md` — Final design

Gate — Design Written: ✅
- [ ] Design document created
- [ ] All template sections completed

Gate — Design Alignment: ✅
- [ ] No conflicts between design sections
- [ ] No omissions from decisions file
- [ ] Terminology consistent throughout

## Summary of Key Decisions

| Decision | Choice |
|----------|--------|
| [decision area] | [choice made] |
| [decision area] | [choice made] |

## Alignment Check Results

- Conflicts: [none / list]
- Omissions: [none / list]
- Terminology: [consistent / fixes applied]

## Deferred

- [Item deferred and reason]

---
Review design and mark approved. Start new conversation with:

Plan - use /agentic-framework/write-plan.md and /planning/[feature-name]-design.md to validate design feasibility, resolve all open questions, and create the delivery plan. Update the design doc if planning reveals gaps or conflicts.

---
```

---

## What NOT to do

- ❌ Write to decisions.md (that file is complete - write to design.md)
- ❌ Batch-write multiple sections at once
- ❌ Skip section validation before writing
- ❌ Deviate from design template structure
- ❌ Add features beyond decisions document content

---

---
**END OF DOCUMENT:** Total sections: 7 | Purpose: Transform brainstorming decisions into structured design documents