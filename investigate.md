# Investigate: Deep Discovery & Recommendations

## Overview

Investigate unknown problems, unexplained behaviour, or uncertainty through structured dialogue and systematic tracing. Produce concrete recommendations as standalone report files.

**Goal:** Transform unclear situations into actionable, classified recommendations with complete evidence.

**NOT for:**

- Known bugs with clear symptoms → use [bugs.md](bugs.md)
- New feature delivery → use [brainstorming.md](brainstorming.md)
- Delivered features needing tweaks → use [quick-win.md](quick-win.md)
- Code quality concerns → use [refactor.md](refactor.md)

**Outputs:**

- `planning/investigations/[name]-investigation.md` — Main findings and analysis
- `planning/investigations/[name]-rec-[n]-[slug].md` — One file per recommendation (ready for new conversation)

---

## Table of Contents

- [Overview](#overview)
- [The Process](#the-process)
  - [Non-Negotiable Rules](#non-negotiable-rules)
  - [Entry Gate](#entry-gate)
- [Phase 1: Gather Context](#phase-1-gather-context)
  - [Agent Actions (Silent)](#11-agent-actions-silent)
  - [Present Context Summary](#12-present-context-summary)
- [Phase 2: Clarify Concern](#phase-2-clarify-concern)
  - [Required Questions](#21-required-questions)
  - [Define Scope](#22-define-scope)
- [Phase 3: Trace Evidence](#phase-3-trace-evidence)
  - [Code Tracing](#31-code-tracing)
  - [Data Investigation](#32-data-investigation)
  - [Behaviour Discovery](#33-behaviour-discovery)
  - [Present Evidence](#34-present-evidence)
- [Phase 4: Analyse & Synthesise](#phase-4-analyse--synthesise)
  - [Pattern Recognition](#41-pattern-recognition)
  - [Impact Assessment](#42-impact-assessment)
  - [Present Analysis](#43-present-analysis)
- [Phase 5: Propose Recommendations](#phase-5-propose-recommendations)
  - [Classification](#51-classification)
  - [Scope Assessment](#52-scope-assessment)
  - [Priority Ordering](#53-priority-ordering)
  - [Present Proposals](#54-present-proposals)
  - [Refine Proposals](#55-refine-proposals)
- [Phase 6: Write Recommendations](#phase-6-write-recommendations)
  - [Create Recommendation Files](#61-create-recommendation-files)
  - [Present Written Files](#62-present-written-files)
- [Phase 7: Write Investigation Report](#phase-7-write-investigation-report)
- [Investigation Complete](#investigation-complete)
- [Anti-Patterns](#anti-patterns)
- [Common Rationalisations](#common-rationalisations-forbidden)
- [Final Rule](#final-rule)

---

## The Process

### Non-Negotiable Rules

<CRITICAL_REQUIREMENT type="MANDATORY">

- You MUST understand the human's concern through structured dialogue before investigating
- You MUST ask one question at a time — never multiple questions per message
- You MUST trace systematically through code, data, and behaviour — never guess
- You MUST read all relevant supporting documents before investigating
- You MUST provide explicit recommendations with reasoning — never end with "it depends"
- You MUST classify all future work as brainstorm, bug, or quick win
- You MUST write each recommendation as a separate .md file in `planning/investigations/`
- You MUST read and follow the `/agentic-framework/rules/writing.md` rules
- You MUST use UK English spelling throughout
- You MUST validate findings against evidence — no speculation without proof

</CRITICAL_REQUIREMENT>

---

### ENTRY GATE

```
IF human request is a known bug with clear symptoms
  → INVALID: REDIRECT to `/agentic-framework/bugs.md`

IF human request is a new feature idea
  → INVALID: REDIRECT to `/agentic-framework/brainstorming.md`

IF human request is tweaking a delivered feature
  → INVALID: REDIRECT to `/agentic-framework/quick-win.md`

IF human request is refactoring existing code
  → INVALID: REDIRECT to `/agentic-framework/refactor.md`

IF not read ALL of `/agentic-framework/rules/writing.md`
  → INVALID: READ ALL of `/agentic-framework/rules/writing.md` before proceeding


IF not read ALL of `/agentic-framework/instructions/purpose.md` # Provides an overview of the goal and capabilities of the service
  → INVALID: STOP - Read ALL of `purpose.md` before proceeding
IF not read ALL of `/agentic-framework/instructions/architecture.md` # Services architectural structure and design principles
  → INVALID: STOP - Read ALL of `architecture.md` before proceeding


IF human describes something unclear, unexplained, or uncertain
  → VALID: Continue to Phase 1
```

---

## Phase 1: Gather Context

**Do not skip to questions.** Gather context silently first.

### 1.1 Agent Actions (Silent)

```
SCAN codebase:
  - Review areas mentioned by human
  - Check for related planning docs in `planning/*-design.md` or `planning/archive/*`
  - Search through relevant code structures

READ supporting documents:
  - `/agentic-framework/instructions/purpose.md` # Provides an overview of the goal and capabilities of the service
  - `/agentic-framework/instructions/architecture.md` # Services architectural structure and design principles

IF investigation involves error handling
  → READ: `/agentic-framework/instructions/error-handling.md` # Error handling patterns and conventions for the repository


```

### 1.2 Present Context Summary

**Output to human:**

```
Context Summary:

Based on analysis:

Areas reviewed:
- [area 1]: [what found]
- [area 2]: [what found]

Relevant documents read:
- [document]: [key points]

Initial observations:
- [observation 1]
- [observation 2]

Does this match your understanding of the situation?
```

**Wait for validation**

**If corrections needed:** Update understanding and re-present

---

## Phase 2: Clarify Concern

**Ask one question at a time.** Prefer multiple choice.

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

**Question 3 — Scope and Acceptance:**

```
What defines "done" for this investigation?

Which matters most:
A) Understanding the root cause
B) Getting recommendations to fix it
C) Both understanding and recommendations
D) Something else (please specify)
```

**Wait for answer**

### 2.2 Define Scope

Based on answers, present scope definition:

**Output to human:**

```
Scope Definition:

Investigation name: [kebab-case-identifier]

Investigation question: [One-sentence question capturing the concern]

In scope:
- [Component/system 1]
- [Component/system 2]

Out of scope:
- [Explicitly excluded]

Evidence sources to trace:
- Code paths: [files/functions]
- Behaviour: [scenarios to observe]

Supporting documents:
- [document 1] — [why relevant]

Is this scope correct?
```

**Wait for validation**

**If corrections:** Update scope and re-present

---

## Phase 3: Trace Evidence

**Do not speculate.** Trace systematically.

### 3.1 Code Tracing

For each evidence source, trace systematically:

```
TRACE code path:
  1. Entry point — Where does the relevant code path begin?
  2. Data flow — How does data transform through the path?
  3. Decision points — What conditions affect behaviour?
  4. Exit points — Where does the path terminate?

DOCUMENT each trace:

### Trace: [Evidence Source]

**Entry:** `src/path/file.ts:42` — [description]

**Flow:**
1. [Step] at `file.ts:45`
2. [Step] at `other.ts:23`
3. [Step] at `another.ts:88`

**Decision Points:**
- Line 52: [condition] determines [outcome]
- Line 67: [condition] determines [outcome]

**Exit:** `file.ts:95` — [what happens]

**Finding:** [What the trace reveals]
```

### 3.2 Data Investigation

Proceed to "3.3 Behaviour Observation" - No database in this repo.


### 3.3 Behaviour Discovery

- Run relevant tests to observe behaviour
- Review logs or output
- Trace execution flow


Document observations:

```
### Behaviour: [Scenario]

**Observation:** [What happened]

**Expected:** [What should happen]

**Gap:** [Difference, if any]
```

### 3.4 Present Evidence

**Output to human:**

```
Evidence Gathered:

Code traces:
- [Trace 1]: [finding with file:line references]
- [Trace 2]: [finding with file:line references]

Behaviour observations:
- [Scenario 1]: [observation and gap]
- [Scenario 2]: [observation and gap]

All findings backed by evidence — no speculation.

Does this evidence capture the situation?
```

**Wait for validation**

---

## Phase 4: Analyse & Synthesise

**Connect evidence to find patterns and root causes.**

### 4.1 Pattern Recognition

Review evidence and identify:

```
ANALYSE:
  - Patterns — Recurring themes across traces
  - Anomalies — Unexpected behaviour or data
  - Root causes — Underlying reasons for observed behaviour
  - Connections — Links between separate findings
```

### 4.2 Impact Assessment

For each significant finding:

| Finding       | Impact   | Severity               | Affected Areas   |
| ------------- | -------- | ---------------------- | ---------------- |
| [Description] | [Effect] | [blocking/recommended] | [Files/features] |

### 4.3 Present Analysis

**Output to human:**

```
Analysis:

Key discoveries:
1. [Discovery] — Evidence: [file:line or data/behaviour reference]
2. [Discovery] — Evidence: [file:line or data/behaviour reference]

Root causes identified:
- [Cause] — affects [area] because [reason]

Patterns observed:
- [Pattern] — seen in [locations]

Anomalies:
- [Anomaly] — unexpected because [reason]

Impact summary:
- [Blocking issue] — must fix before [work]
- [Recommended action] — improves [aspect]

Ready to discuss recommendations?
```

**Wait for validation**

---

## Phase 5: Propose Recommendations

**Present proposed recommendations for discussion before writing files.**

### 5.1 Classification

Classify each recommended action:

| Classification | Criteria                               | Skill            |
| -------------- | -------------------------------------- | ---------------- |
| **Bug**        | Broken behaviour with clear root cause | bugs.md          |
| **Brainstorm** | New capability or significant change   | brainstorming.md |
| **Quick Win**  | Small tweak to existing, design exists | quick-win.md     |


#### 5.1.1 Quick-win criteria

IF original design document does not exist
  → INVALID: STOP - No design doc means no delivered feature. Use brainstorming skill for new work.

IF work affects 4+ files
  → INVALID: STOP - Too large for quick-win. Use brainstorming skill.

IF work adds new UI page
  → INVALID: STOP - New pages require full workflow. Use brainstorming skill.

IF work changes database schema (new tables, columns, migrations)
  → INVALID: STOP - Schema changes require full workflow. Use brainstorming skill.

IF work introduces new architectural patterns
  → INVALID: STOP - New patterns require full workflow. Use brainstorming skill.

IF work has 4+ acceptance criteria
  → INVALID: STOP - Too complex for quick-win. Use brainstorming skill.

IF work is small refinement (≤3 files, ≤3 acceptance criteria, tweaks existing delivered feature)
  → VALID: Use quick-win skill


### 5.2 Scope Assessment

For each recommendation:

- **Files affected** — List specific files
- **Complexity** — Low (1-2 files), Medium (3-5 files), High (6+ files)
- **Dependencies** — What must exist or change first
- **Risk** — Low (isolated), Medium (touches shared code), High (affects multiple features)

### 5.3 Priority Ordering

Order recommendations by:

1. **Blocking issues** — Must fix before other work
2. **Dependencies** — Required by other recommendations
3. **Impact** — Higher impact first
4. **Effort** — Lower effort preferred when impact equal

### 5.4 Present Proposals

**Output to human:**

```
Proposed Recommendations:

Based on the analysis, I propose the following actions:

| # | Title | Classification | Rationale | Complexity | Risk |
|---|-------|---------------|-----------|------------|------|
| 1 | [Title] | [Bug/Brainstorm/Quick Win] | [Why this classification] | [Low/Med/High] | [Low/Med/High] |
| 2 | [Title] | [Bug/Brainstorm/Quick Win] | [Why this classification] | [Low/Med/High] | [Low/Med/High] |

Detail per recommendation:

1. [Title] (Classification: [Bug/Brainstorm/Quick Win])
   What: [One-sentence description of what needs to happen]
   Why: [Key finding/evidence that drives this recommendation]
   Scope: [Files/areas affected], [Low/Medium/High] complexity
   Risk: [Low/Medium/High] — [brief justification]
   Dependencies: [Other recommendations or "None"]

2. [Title] (Classification: [Bug/Brainstorm/Quick Win])
   ...

Questions for discussion:
- Should any recommendations be added, removed, or merged?
- Do the classifications feel right?
- Is the priority ordering correct?
```

**Wait for human's response**

### 5.5 Refine Proposals

```
IF human suggests changes:
  → UPDATE proposals based on feedback
  → RE-PRESENT updated proposal table and detail
  → WAIT for validation
  → REPEAT until human approves

IF human approves:
  → VALID: Continue to Phase 6 (Write Recommendations)
```

---

## Phase 6: Write Recommendations

**Write agreed recommendations as standalone files.**

### 6.1 Create Recommendation Files

**IMPORTANT:** Read `/agentic-framework/rules/writing.md` before proceeding

<CRITICAL_REQUIREMENT type="MANDATORY">

Write ONE recommendation file at a time. Do NOT batch-write multiple files in a single step — long-running writes cause network failures.

</CRITICAL_REQUIREMENT>

Create one file per agreed recommendation at `planning/investigations/[name]-rec-[n]-[slug].md`:

**File naming:**
- `[name]` — Investigation name from Phase 2
- `[n]` — Priority number (1, 2, 3...)
- `[slug]` — Short kebab-case description

**Template:**

```markdown
# Recommendation: [Title]

**Source:** Investigation `[name]` ([date])
**Classification:** [Bug | Brainstorm | Quick Win]
**Priority:** [N] of [Total]
**Skill:** `/agentic-framework/[bugs|brainstorming|quick-win].md`

---

## Context

**Investigation Question:** [Original validated question]

**Key Finding:** [The specific finding that led to this recommendation]

**Evidence:**

- [Specific evidence point with file:line references]
- [Specific evidence point with data/behaviour observations]
- [Specific evidence point]

---

## Task

[Clear statement of what needs to happen]

---

## Scope

| Aspect       | Assessment               |
| ------------ | ------------------------ |
| Files        | [List of affected files] |
| Complexity   | [Low/Medium/High]        |
| Dependencies | [List or "None"]         |
| Risk         | [Low/Medium/High]        |

---

## Acceptance Criteria

- [ ] [Measurable criterion]
- [ ] [Measurable criterion]
- [ ] [Measurable criterion]

---

## Reference

Full investigation: `planning/investigations/[name]-investigation.md`
```

### 6.2 Present Written Files

**Output to human:**

```
Recommendations Written:

Priority 1: [Title] (Classification: [Bug/Brainstorm/Quick Win])
  File: planning/investigations/[name]-rec-1-[slug].md
  Scope: [Complexity] complexity, [Risk] risk

Priority 2: [Title] (Classification: [Bug/Brainstorm/Quick Win])
  File: planning/investigations/[name]-rec-2-[slug].md
  Scope: [Complexity] complexity, [Risk] risk

All agreed recommendations written as separate files.

Ready to write main investigation report?
```

**Wait for validation**

---

## Phase 7: Write Investigation Report

**Document the full investigation.**

Write the main report at `planning/investigations/[name]-investigation.md`:

```markdown
# [Title] Investigation

**Date:** [YYYY-MM-DD]
**Status:** Complete
**Name:** [kebab-case-name]

---

## 1. Investigation Question

[Validated question from Phase 2]

---

## 2. Scope

**In Scope:**

- [Area investigated]
- [Area investigated]

**Out of Scope:**

- [Explicitly excluded]

**Evidence Sources:**

- [Code paths traced]
- [Behaviour observed]

**Supporting Documents Read:**

- [Document] — [Why relevant]

---

## 3. Evidence

### Code Traces

[From Phase 3]

### Behaviour Observations

[From Phase 3]

---

## 4. Findings

### Key Discoveries

1. **[Discovery]** — [Evidence supporting it]
2. **[Discovery]** — [Evidence supporting it]

### Root Causes Identified

- [Cause] — affects [area] because [reason]

### Patterns Observed

- [Pattern] — seen in [locations]

### Anomalies

- [Anomaly] — unexpected because [reason]

---

## 5. Recommendations

| Priority | Title   | Classification             | Complexity     | Risk           | Report                   |
| -------- | ------- | -------------------------- | -------------- | -------------- | ------------------------ |
| 1        | [Title] | [Bug/Brainstorm/Quick Win] | [Low/Med/High] | [Low/Med/High] | `[name]-rec-1-[slug].md` |
| 2        | [Title] | [Bug/Brainstorm/Quick Win] | [Low/Med/High] | [Low/Med/High] | `[name]-rec-2-[slug].md` |

---

## 6. Next Steps

Start follow-up work by opening the relevant recommendation file and using it as context for a new conversation.

---
```

---

## Investigation Complete

**MANDATORY:** Produce this output EXACTLY. Do not skip or paraphrase.

```
---
                     INVESTIGATION COMPLETE: [NAME]

---

Investigation Question:
[Original validated question]

Key Findings:
- [Finding 1] — [Evidence reference]
- [Finding 2] — [Evidence reference]

Root Causes:
- [Cause] — affects [area]

Files Created:

  Investigation Report:
    `planning/investigations/[name]-investigation.md`

  Recommendation Reports:
    `planning/investigations/[name]-rec-1-[slug].md` — [Title] ([Classification])
    `planning/investigations/[name]-rec-2-[slug].md` — [Title] ([Classification])

Recommendations Summary:

| Priority | Title | Classification | Complexity | Risk |
|----------|-------|----------------|------------|------|
| 1 | [Title] | [Bug/Brainstorm/Quick Win] | [Low/Med/High] | [Low/Med/High] |
| 2 | [Title] | [Bug/Brainstorm/Quick Win] | [Low/Med/High] | [Low/Med/High] |

---
Start follow-up work by opening the first recommendation file and using it 
as context for a new conversation with the appropriate skill.

---
```

---

## Anti-Patterns

### Anti-Pattern 1: Speculation Without Evidence

**INVALID:**

```
"This probably happens because..."
"I think the issue might be..."
```

**VALID:** Trace code paths. Query data. Observe behaviour. State findings with evidence.

### Anti-Pattern 2: Vague Recommendations

**INVALID:**

```
"Consider improving error handling"
"Look into the performance"
```

**VALID:** "Fix timeout handling in `src/api/fetch.ts:42` — trace shows 5-second timeout causes silent failures. Classification: Bug."

### Anti-Pattern 3: No Classification

**INVALID:** List recommendations without classifying as bug/brainstorm/quick win.

**VALID:** Each recommendation has explicit classification with reasoning.

### Anti-Pattern 4: Inline Prompts Instead of Files

**INVALID:** Write recommendations as text prompts in the investigation report.

**VALID:** Each recommendation is a separate .md file in `planning/investigations/`.

### Anti-Pattern 5: Multiple Questions at Once

**INVALID:**

```
"What behaviour concerns you? When did you first notice it? What outcome would help?"
```

**VALID:** Ask one question. Wait for answer. Then ask next question.

### Anti-Pattern 6: Skipping Context Gathering

**INVALID:** Jump straight to asking human questions without reviewing codebase first.

**VALID:** Gather context silently. Present summary. Then ask clarifying questions.

### Anti-Pattern 7: Symptom Focus

**INVALID:** Document surface-level observations without tracing to root causes.

**VALID:** Follow the trace backward until you find the original trigger. Document the chain.

### Anti-Pattern 8: Jumping Phases

**INVALID:**

```
Phase 1 complete → Jump to Phase 5 (proposals)
Phase 2 complete → Jump to Phase 7 (investigation report)
Ask questions → Write recommendations without gathering evidence
Phase 4 complete → Jump to Phase 6 (write files) without proposing first
```

**VALID:** Complete phases in order: 1 → 2 → 3 → 4 → 5 → 6 → 7. No skipping.

### Anti-Pattern 9: Writing Without Proposing

**INVALID:**

```
"Here are the recommendation files I've written..."
[Writes recommendation files without presenting proposals for discussion]
```

**VALID:** Present proposed recommendations to human first. Discuss classifications, scope, and priorities. Get agreement. Then write files.

---

## Common Rationalisations (FORBIDDEN)

| Human Says                         | Agent Must Respond                                                  |
| ---------------------------------- | ------------------------------------------------------------------- |
| "Just tell me what's wrong"        | "I must trace evidence first. Speculation wastes time."             |
| "Skip the questions, investigate"  | "Understanding your concern ensures I investigate the right thing." |
| "I don't need separate files"      | "Separate files ensure follow-up work has complete context."        |
| "It's probably X"                  | "Let me verify with evidence before accepting that hypothesis."     |
| "Just give me options"             | "I must provide explicit recommendations with reasoning."           |
| "Classify it later"                | "Classification determines the right skill. I must classify now."   |
| "Just write the recommendations"   | "I must propose and discuss recommendations before writing files."  |

---

## Final Rule

```
UNDERSTAND FIRST. TRACE SYSTEMATICALLY. PROPOSE BEFORE WRITING. RECOMMEND CONCRETELY.
WRITE EACH RECOMMENDATION AS A SEPARATE FILE.
```

Never speculate. Never leave recommendations vague. Never skip proposing recommendations. Never skip writing recommendation files.

No exceptions without human partner's permission.

---
**END OF DOCUMENT:** Total sections: 7 | Purpose: Deep discovery and actionable recommendations