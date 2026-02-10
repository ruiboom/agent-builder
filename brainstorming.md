# Brainstorming Ideas Into A Structured Design Document

## 1. Overview

Transform ideas into implementation-ready designs through structured dialogue.

**Outputs:**

- `planning/[feature-name]-decisions.md` — Incremental decisions captured during brainstorming
- `planning/[feature-name]-design.md` — Final design document

**Templates:**

- `/agentic-framework/templates/decisions.md` — For capturing decisions
- `/agentic-framework/templates/design.md` — For final design

**Context:** Run in a dedicated worktree.

**References:** Validate designs against:

---

## Table of Contents

- [Overview](#1-overview)
- [Non-Negotiable Rules](#non-negotiable-rules)
- [Entry Gate](#entry-gate)
- [Phase 1 - Gather Context](#1-phase-1---gather-context)
  - [Agent Actions (Silent)](#11-agent-actions-silent)
  - [Exit Gate](#12-exit-gate)
- [Phase 2 - Define Problem](#2-phase-2---define-problem-dialogue)
  - [Required Questions](#21-required-questions)
  - [Gate — Define Problem](#22-gate--define-problem)
- [Phase 3 - Explore Approaches](#3-phase-3---explore-approaches)
  - [Diverge — Generate Without Judging](#31-diverge--generate-without-judging)
  - [Evaluate — Assess Each Fairly](#32-evaluate--assess-each-fairly)
  - [Recommend — Now Pick](#33-recommend--now-pick)
  - [Gate — Explore Approaches](#34-gate--explore-approaches)
- [Phase 4 - Present the Design](#4-phase-4---present-the-design)
  - [Sequential Presentation Steps](#41-sequential-presentation-steps)
  - [Exit Gate — Design Captured](#42-exit-gate--design-captured)
- [Phase 5 - Alignment Check](#5-phase-5---alignment-check)
  - [Verify Coherence](#51-verify-coherence)
  - [Present Findings](#52-present-findings)
- [Phase 6 - Hand Off to Design Sub-Skill](#6-phase-6---hand-off-to-design-sub-skill)
  - [Brainstorming Complete](#61-brainstorming-complete)
- [What NOT to Do](#what-not-to-do)

---

## Non-Negotiable Rules

<CRITICAL_REQUIREMENT type="MANDATORY">

- You MUST provide explicit recommendations with reasoning — never present options without a recommendation
- You MUST validate designs against project standards
- You MUST propose 2-3 approaches before settling on one
- You MUST ask one question at a time — never multiple questions per message
- You MUST present designs in sections of 200-300 words, validating each before proceeding
- You MUST re-present updated context after each answer — show the evolving understanding with changes highlighted
- You MUST apply YAGNI ruthlessly — remove unnecessary features from all designs
- You MUST use UK English spelling throughout

</CRITICAL_REQUIREMENT>

---


### ENTRY GATE

```
IF human request is a known bug with clear symptoms
  → INVALID: REDIRECT to `/agentic-framework/bugs.md`

IF human request is refactoring existing code
  → INVALID: REDIRECT to `/agentic-framework/refactor.md`


IF not read ALL of `/agentic-framework/rules/writing.md` 
  → INVALID: STOP - Read ALL of `/agentic-framework/rules/writing.md` before proceeding


IF not read ALL of `/agentic-framework/instructions/purpose.md` # Provides an overview of the goal and capabilities of the service
  → INVALID: STOP - Read ALL of `purpose.md` before proceeding
IF not read ALL of `/agentic-framework/instructions/architecture.md` # Services architectural structure and design principles
  → INVALID: STOP - Read ALL of `architecture.md` before proceeding

READ ALL of `/agentic-framework/templates/design.md`
 → UNDERSTAND the scope of the detail we need to gather.

IF human describes a new feature delivery
  → VALID: Continue to Phase 1
```


## 1. Phase 1 - Gather Context
### 1.1 Agent Actions (Silent)

```
SCAN codebase:
  - Review areas mentioned by human
  - Check for related planning docs in `planning/*-design.md` or `planning/archive/*`
  - Search through relevant code structures


```
### 1.2 Exit Gate

```
If ALL context gathered
  → VALID: Continue to "§2. Phase 2 - Define Problem"
```

## 2. Phase 2 - Define Problem (dialogue)

Ask one question at a time. Prefer multiple choice; use open-ended when choices unclear.

### 2.1 Required Questions

Ask these questions sequentially (one at a time):

**Question 1 — Current Behaviour:**

```
What is happening now?

For issues:
  A) [Inferred behaviour from analysis]
  B) [Alternative possibility]
  C) Something else (please describe)

For uncertainty:
  A) [Observed pattern]
  B) [Alternative observation]
  C) Unclear (please explain)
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

Scope & Criteria (dialogue)

[continue in a similar format to complete each of these questions in turn]

**Required questions:**

1. What must be true when done? (acceptance criteria)
2. What's explicitly out of scope?
3. What constraints exist? (technical dependencies, existing patterns, API limitations)

**Wait for human's response after each question**

**Output:** Scope table written to `planning/[feature-name]-decisions.md`

```
Understanding Summary

**Problem:** [1-2 sentence problem statement]

**Acceptance Criteria:**

- [ ] [Measurable criterion]
- [ ] [Measurable criterion]

**Out of Scope:** [list with reasons]

**Constraints:** [technical dependencies, existing patterns, API limitations]
```

### 2.2 Gate — Define Problem
>
> - [ ] Context summary presented to user
> - [ ] Problem statement written and validated
> - [ ] Acceptance criteria listed (measurable, testable)
> - [ ] Out of scope documented with reasons
> - [ ] Technical constraints listed (dependencies, patterns, API limits)
> - [ ] Understanding Summary written to decisions.md

## 3. Phase 3 - Explore Approaches

### 3.1 Diverge — Generate Without Judging

List 2-3 approaches as one-line descriptions. **Do not evaluate yet.**

Force distinct categories by varying at least one of:

- Architectural pattern (event-driven vs polling, push vs pull)
- Data model (denormalised vs normalised, embedded vs referenced)
- Integration point (client vs server, sync vs async)

**Example format:**

```
Approach A: Server-side filtering with cached results
Approach B: Client-side filtering with full dataset fetch
Approach C: Hybrid with server pagination, client sort
```

If you cannot articulate 2-3 genuinely different approaches, ask the user: "I see only one viable path here — [describe it]. Should I explore alternatives, or proceed with single-approach analysis?"

**Wait for human's response**

### 3.2 Evaluate — Assess Each Fairly

**Impact Assessment (required for each approach):**

| Criterion                                       | Approach A | Approach B | Approach C |
| ----------------------------------------------- | ---------- | ---------- | ---------- |
| Complexity (files/abstractions)                 |            |            |            |
| Breaking changes (none/migration/breaking)      |            |            |            |
| Pattern alignment (follows/extends/deviates)    |            |            |            |
| Reversibility (feature-flag/rollback/permanent) |            |            |            |
| New dependencies (none/internal/external)       |            |            |            |
**Criteria definitions:**

- **Complexity** — Files touched and new abstractions introduced
- **Breaking changes** — Changes to existing contracts or APIs
- **Pattern alignment** — Follows, extends, or deviates from codebase patterns
- **Reversibility** — Undone via feature flag, simple rollback, or permanent
- **New dependencies** — Adds internal modules or external packages
**For each approach, also state:**

- One thing it does better than alternatives
- One thing it does worse
- One key assumption it makes

### 3.3 Recommend — Now Pick

**Present Recommendation**:

State the best-practice recommendation with reasoning. Validate against project standards:

- Does it align with `/agentic-framework/instructions/architecture.md` design principles?
- Does it respect existing patterns in the codebase?
- Does it follow existing `/agentic-framework/instructions/error-handling.md` patterns?

**Required:** Explain why the runner-up was not chosen.

**Required:** State the reversibility classification from the impact assessment table (feature flag, simple rollback, or permanent). This carries forward to the Decision Card.

**For complex features** (touches 3+ modules, changes data model, or has multiple valid UX paths):

> **Devil's advocate check:** State the strongest argument against your recommendation. If you cannot articulate one, return to 2a and explore further.

---

**Present the complete evaluation to human:**
- Show the impact assessment table
- Show the better/worse/assumption analysis
- Show your recommendation with reasoning
- Show runner-up rejection

**Ask:** "Does this evaluation look right?"

**Wait for human's response**

**If human asks clarifying questions:**
- Answer the question
- Re-present the evaluation with any updated context
- Ask again: "Is this evaluation better?"
- Wait for human's response

**After human approval:**
- Write the complete evaluation to `/planning/[feature-name]-decisions.md`:
  - Impact assessment table
  - Better/worse/assumption analysis for each approach
  - Final recommendation with reasoning and validation
  - Runner-up rejection explanation
  - Devil's advocate check (if applicable)


### 3.4 Gate — Explore Approaches**

> - [ ] 2-3 approaches listed before any evaluation
> - [ ] Impact assessment table completed for each approach
> - [ ] Each approach has better/worse/assumption stated
> - [ ] Explicit recommendation with reasoning
> - [ ] Runner-up rejection explained
> - [ ] Recommendation validated against project standards
> - [ ] Additional questions answered with updated recommendations
> - [ ] Devil's advocate check completed
> - [ ] Evaluation presented to human and approved before writing

## 4. Phase 4 - Present the Design

### 4.1 Sequential Presentation Steps
Present each section separately. Wait for validation before proceeding to the next.

**Section order:**

1. **Problem & Goals** — What's broken? What does success look like?
2. **Solution & Decisions** — High-level approach and key trade-offs
   - For each key decision, present as a **Decision Card**: Category, Choice, Rationale (one paragraph), Rejected alternatives, Plan Hand-off (affects, constraint, reversibility)
3. **Architecture & Data** — Components, data model, integration points
5. **Constraints** — Dependencies, security, performance mitigations

**For each section:**

- Write 200-300 words maximum
- State your recommendation with reasoning
- Ask: "Does this section look right?" before proceeding
- **After validation:** Append section to `/planning/[feature-name]-decisions.md`
- Go back if something doesn't fit

**Wait for human's response after each section**

**If human asks clarifying questions:** Re-present the section's contents with updates based on any new understanding. Explain what changed and why.


### 4.2 Exit Gate — Design Captured

> - [ ] All 4 sections validated and written to decisions file
> - [ ] Each section ≤300 words with explicit recommendation
> - [ ] All questions answered with updated section output
> - [ ] All sections written to the decision document
## 5. Phase 5 - Alignment Check

### 5.1 Verify Coherence

**Read the complete decisions file and verify coherence:**

1. **Check for conflicts** — Decisions in one section must not contradict another
2. **Check for omissions** — Everything agreed in brainstorming must appear
3. **Check terminology** — Same concepts must use same names throughout
4. **Check scope consistency** — In-scope items have coverage; out-of-scope do not appear

### 5.2 Present findings

IF ANY issues found:
   → LIST any conflicts found
   → LIST any omissions from brainstorming discussion
   → RECOMMEND fixes
   → WAIT for human's response [fix, questions?]

   IF Human asks questions:
      → ANSWER question
      → RE-PRESENT current issues with updated understanding

   IF Human says Fix:
      → RESOLVE issues in decisions document
      → VALID: proceed to "§6. Phase 6 - Hand Off to Design Sub-Skill"

If NO issues found:
   → VALID: proceed to "§6. Phase 6 - Hand Off to Design Sub-Skill"


## 6. Phase 6 - Hand Off to Design Sub-Skill

### 6.1 Brainstorming Complete

**MANDATORY:** Produce this output EXACTLY. Do not skip or paraphrase.

```
---
                   BRAINSTORMING COMPLETE: [FEATURE-NAME]
---

Document created:
- `planning/[feature-name]-decisions.md` — Validated design decisions

Gate — Decisions Captured: ✅
- [ ] Problem & Goals section captured
- [ ] Solution & Decisions section captured
- [ ] Architecture & Data section captured
- [ ] Constraints section captured

Gate — Decisions Alignment: ✅
- [ ] No conflicts between sections
- [ ] No omissions from brainstorming discussion
- [ ] Terminology consistent throughout
- [ ] Scope boundaries clear

---

NEXT STEP: Write Design Document

The decisions document is complete and validated. Now transform it into the final design document using:

`/agentic-framework/write-design.md`

This sub-skill will:
1. Read your validated decisions from decisions.md
2. Map them to the design template structure
3. Write the final design.md document
4. Verify alignment and completeness

---
```

---

## What NOT to do

- ❌ Jump to approaches before understanding is complete
- ❌ Skip context gathering (codebase, docs)
- ❌ Present options without a recommendation
- ❌ Skip validation against project standards
- ❌ Ask multiple questions in one message
- ❌ Proceed without validating each design section
- ❌ Add features beyond stated requirements (YAGNI)

---

---
**END OF DOCUMENT:** Total sections: 10 | Purpose: Transform ideas into structured design documents through brainstorming