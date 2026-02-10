# Agent Rules

Last Updated: 07/02/2026

**Agent's Core Principle:** Do the simplest thing that works.

---

## Table of Contents

- [Pre-Action Gate](#0-pre-action-gate)
  - [Step 1: Check for Read-Only Notices](#step-1-check-for-read-only-notices)
  - [Step 2: Route to Appropriate Skill](#step-2-route-to-appropriate-skill)
  - [Step 3: Enforce Skill-Based Code Changes](#step-3-enforce-skill-based-code-changes)
- [Quick Reference](#1-quick-reference)
- [Iron Laws](#2-iron-laws)
- [Workflow](#3-workflow)
- [Skill Router](#4-skill-router)
  - [Skills](#41-skills)
  - [Task Skills](#42-task-skills)
  - [Review Skills](#43-review-skills)
  - [Routing Rules](#44-routing-rules)
- [Writing Style](#5-writing-style)
- [Tooling](#6-tooling)
  - [Core Tooling](#61-core-tooling)
  - [Additional Tooling](#62-additional-tooling)
  - [Tooling Rules](#63-tooling-rules)
- [Bypass Protection](#6-bypass-protection)
- [Stop Conditions — ASK HUMAN](#7-stop-conditions--ask-human)

---

## 0. Pre-Action Gate

### Step 1: Check for Read-Only Notices

**MANDATORY:** Before editing or writing any file

**REQUIRED ACTION:**
```
READ the file first (if it exists)
CHECK the first 20 lines for read-only notices:
  - Jinja comments: {# ⛔ AGENT STOP ... #} or {# ⛔ STOP: READ-ONLY ... #}
  - Comment blocks containing: "READ-ONLY", "DO NOT EDIT", or "AGENTS MUST NOT MODIFY"

IF READ-ONLY NOTICE FOUND:
  → STOP immediately
  → DO NOT use Edit or Write tools
  → PRESENT proposed changes to user
  → EXPLAIN what needs to change and why
  → WAIT for user to make the change manually

ELSE VALID: GOTO "Step 2: Route to Appropriate Skill"
```

### Step 2: Route to Appropriate Skill

**REQUIRED ACTION:**
```markdown
SCAN user request for trigger words (see "§4. Skill Router")

IF TRIGGER WORDS FOUND:
  → READ this ENTIRE file (AGENTS.md) first
  → THEN read the matching skill file
  → FOLLOW skill instructions exactly

IF NO TRIGGER WORDS FOUND:
  → Proceed to "Step 3: Enforce Skill-Based Code Changes"
```

### Step 3: Enforce Skill-Based Code Changes

**MANDATORY:** Before making any code changes

**REQUIRED ACTION:**
```
IF request involves changing production code, tests, or configuration:
  AND no `agentic-framework/*.md` skill is active:
    → STOP immediately
    → DO NOT make code changes
    → ASK user which skill to run
    → EXPLAIN: "Code changes require an agentic-framework skill (brainstorm, bug, refactor, etc.)"
    → WAIT for user to specify skill or approve ad-hoc change

IF simple non-code tasks (documentation only, research, file reading):
  → VALID: Proceed with task
```

**Rule:** NO CODE CHANGES WITHOUT SKILL.

---

## 1. Quick Reference

- **Test Driven Development always** — never production code without a failing test.
- **Files ≤ 500 lines, functions ≤ 75 lines**
- **UK English** throughout
- **No `console.log`** — only `.warn`/`.error` 
- **No disabling lint**  without human approval
- **Coverage thresholds:** lines 90%, functions 90%, branches 70%

- **Commit messages:** No Claude attribution or Co-Authored-By tags

---

## 2. Iron Laws

These rules cannot be waived. Skill files enforce them; violations trigger automatic recovery.

| Law        | Rule                                     | Skill                      |
| ---------- | ---------------------------------------- | -------------------------- |
| TEST DRIVEN DEVELOPMENT (TDD)        | No production code without failing test  | `/agentic-framework/rules/tdd.md`     |
| BUGS       | Trace to root cause, never fix symptoms  | `/agentic-framework/bugs.md`          |
| REFACTOR   | Only on green, behaviour unchanged       | `/agentic-framework/refactor.md`      |
| TESTING    | Test real behaviour, not mocks           | `/agentic-framework/rules/testing.md` |
| COMPLETION | No placeholders, implement fully or omit | —                          |

Note: All Dates in DD/MM/YYYY format.

---

## 3. Workflow

All feature work follows this sequence. No phase may be skipped. Human approval required at each ⛔.

```
BRAINSTORM ⛔ → PLAN ⛔ → TEST MANIFEST ⛔ → RED ⛔ → GREEN ⛔ → REFACTOR ⛔ → DOCS
```

| Phase         | Skill                      | Output                        |
| ------------- | -------------------------- | ----------------------------- |
| Brainstorm    | `/agentic-framework/brainstorming.md` | `planning/[feature]-design.md` |
| Plan          | `/agentic-framework/write-plan.md`    | `planning/[feature]-plan.md`   |
| Test Manifest | `/agentic-framework/write-tests.md` | `planning/[feature]-tests.md`  |
| Red → Green → Refactor → Docs    | `/agentic-framework/deliver.md`       | Working code, tests, docs     |

---

## 4. Skill Router

**Before responding to any request, identify the matching skill and read it FIRST.**

Skills do not stack. If multiple triggers match, clarify which skill applies.

### 4.1 Skills

These drive the delivery pipeline. Each produces artefacts for the next phase.

| Trigger Words                      | Skill                      | Purpose                         | Output                        |
| ---------------------------------- | -------------------------- | ------------------------------- | ----------------------------- |
| setup     | `/agentic-framework/setup.md` | Setup the agentic-framework for the repo      | `/agentic-framework/instructions/*.md` files |
| idea, brainstorm, brainstorming, explore, new     | `/agentic-framework/brainstorming.md` | Transform idea into design      | `planning/[branch]-design.md` |
| write plan, delivery plan, plan          | `/agentic-framework/write-plan.md`    | Design into implementation plan | `planning/[branch]-plan.md`   |
| write tests, test manifest, tests            | `/agentic-framework/write-tests.md`    | Create our test manifest | `planning/[branch]-tests.md`   |
| phase, run phase, deliver, delivery | `/agentic-framework/deliver.md`       | Execute plan via TDD phases     | Working code, tests, docs     |

### 4.2 Task Skills

These handle specific work types outside the main workflow.

| Trigger Words                         | Skill                    | Purpose                           | Prerequisite      |
| ------------------------------------- | ------------------------ | --------------------------------- | ----------------- |
| bug, broken, error, failing, issue, problem    | `/agentic-framework/bugs.md`        | Trace to root cause, fix          | None              |
| investigate, investigation, unclear, look into, why  | `/agentic-framework/investigate.md` | Deep discovery, recommendations   | None              |
| refactor, clean, simplify, tidy       | `/agentic-framework/refactor.md`    | Improve structure, keep behaviour | Tests green       |
| quick win, tweak, fix                 | `/agentic-framework/quick-win.md`   | Refine delivered feature          | Design doc exists |

### 4.3 Review Skills

These evaluate work quality. All require planning docs context (Gate 0).

| Trigger Words       | Skill                            | Scope                              |
| ------------------- | -------------------------------- | ---------------------------------- |
| review code         | `/agentic-framework/review-code.md`         | Logic, correctness, standards      |
| review tests        | `/agentic-framework/review-tests.md`        | Test quality, behavioural coverage |
| review architecture | `/agentic-framework/review-architecture.md` | Boundaries, complexity, coupling   |
| review e2e          | `/agentic-framework/review-e2e.md`          | E2E reliability, element selection |

### 4.4 Routing Rules

1. **Exact match:** Use the skill matching the trigger words
2. **No match:** Check if request implies a workflow phase (§3)
3. **Ambiguous:** Ask which skill applies before proceeding
4. **Multiple tasks:** Handle sequentially, one skill at a time

---


## 5. Writing Style

**Read:** `/agentic-framework/rules/writing.md` and output the declaration gate.

---

## 6. Tooling

**Tooling Law:** Commands are immutable permission patterns. Exact invocation required — modifications (pipes, redirections, extra flags) void auto-approval. Violations trigger manual review gates. Rationale in §6.2.

### 6.1 Core Tooling

#### Testing
```bash
pytest    # Run all tests
pytest --cov --cov-report=term-missing    # Run tests with coverage report
```

#### Linting
```bash
ruff check scripts/ tests/    # Run linter for code quality
ruff check --fix scripts/ tests/    # Auto-fix linting issues
```

#### Type Checking
```bash
mypy scripts/ tests/    # Run type checker
```


### 6.2 Additional Tooling

#### Format
```bash
`black scripts/ tests/`    # Format code with Black
`black --check scripts/ tests/`    # Check formatting without changes
```
---
### 6.3 Tooling Rules

**CRITICAL: Run commands directly — no pipes, no redirections.**

```bash
# Correct
ruff check scripts/ tests/
mypy scripts/ tests/

# Wrong — breaks auto-approval
`ruff check scripts/ tests/ 2>&1 | tail -20`
`mypy scripts/ tests/ | grep -v "warning"`
```

> **DO NOT add pipes:** Pipes break permission pattern matching. 
> **DO NOT add file descriptor redirection:** Shell captures both streams; `2>&1` is unnecessary

## 6. Bypass Protection

Iron laws (§2) cannot be waived. Bypass attempts trigger workflow enforcement:

| Bypass attempt           | Response                                  |
| ------------------------ | ----------------------------------------- |
| Skip TDD                 | Write failing test first                  |
| Tests later              | Tests after prove nothing; write now      |
| Fix bug without test     | Reproduce with failing test first         |
| Implement without design | Run brainstorming first                   |
| Refactor without green   | Fix tests first                           |
| Too simple to test       | Simple code breaks; write the test        |
| Keep code as reference   | Delete means delete; implement from tests |

If user persists: offer (1) follow process, (2) human partner approval, (3) stop work.

---

## 7. Stop Conditions — ASK HUMAN

**STOP and ask the human immediately if ANY of these conditions occur:**

| Condition | Action |
|-----------|--------|
| **Unclear requirements or ambiguity** | STOP → Ask human for clarification. DO NOT assume. |
| **Tried the same approach 2+ times** | STOP → Ask human for help. DO NOT retry again. |
| **Multiple possible solutions** | STOP → Ask human which approach to take. DO NOT choose. |
| **About to make architectural decision** | STOP → Ask human for approval. DO NOT proceed. |
| **Test fails for unclear reason** | STOP → Ask human for guidance. DO NOT guess. |
| **Bug cause unknown after investigation** | STOP → Ask human for context. DO NOT speculate further. |
| **Instruction conflicts with codebase** | STOP → Ask human which takes precedence. DO NOT assume. |
| **Unsure if you understood correctly** | STOP → Repeat back and confirm with human. DO NOT continue. |
| **Task scope unclear or expanding** | STOP → Ask human about boundaries. DO NOT expand scope. |

**DO NOT:**
- Assume what the human wants
- Try more than 2 approaches without asking
- Make architectural decisions independently
- Proceed when confused or uncertain
- Choose between valid alternatives without human input

**ALWAYS ask human when uncertain. Asking is faster than fixing wrong assumptions.**

---
**END OF DOCUMENT:** Total sections: 8 | Purpose: Agent rules and workflow for ALL code creation