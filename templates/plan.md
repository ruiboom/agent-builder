# [Feature Name] Planning Document

**Design doc**: `/planning/[feature-name]-design.md`  
**Status**: Draft

---

## Progress

- Phase [N]: [Brief description of what was delivered/changed in this phase]
- Phase [N-1]: [Previous phase completion notes]

**Current focus**: [What's being worked on right now]

---

## 1. Objective

See [feature name]-design.md Section 1 (Problem Statement) and Section 2.1 (Goals).

Summary: [One Line Summary].
---

## 2. Scope

See [feature name]-design.md Section 2 (Goals & Non-Goals) for complete scope definition.

In Scope Summary:
[bullet list of in-scope titles]


Out of Scope Summary:
[bullet list of out-of-scope titles]

---

## 3. Test Strategy Overview

[High-level approach to testing this feature. Include:]

### High-Level Test Areas

### [Module/Component Name] (`path/to/file.ts`)

- [Test scenario description]
- [Another test scenario]
- [Edge case or error condition]

### [Another Module/Component]

- [Test scenario]
- [Test scenario]

**Test execution order:**

1. [Module name] Write tests first, implement helpers
2. [Module name] Write tests first, implement integration
3. [Component name] Write tests first, implement UI

---

## 4. Implementation Approach

[Technical design showing how the solution works. Include:]

- Architecture decisions and patterns
- Data flow between components
- Key algorithms or business logic
- Integration points with existing systems
- Security/performance considerations

### 4.0 Decision References

| Decision | Category | Choice | Constraint | Reversibility |
| -------- | -------- | ------ | ---------- | ------------- |
| [Name]   | [Cat]    | [What] | [Limit]    | [Type]        |

> Extracted from design document Section 3.2 Decision Cards. Each decision's "Affects" field maps to components described below.

### [Optional: Subsection for complex areas]

[Detailed explanation of a specific technical approach]

---

## 5. Files Affected

### New Files

- `/path/to/new/file.extension` - [Brief description of purpose]
- `/path/to/different/files.extension` - [Brief description of purpose]


### Modified Files

- `path/to/existing/file.ts` — [What changes and why]
- `path/to/another/file.ts` — [Specific modifications needed]

---

## 6. Dependencies

### NPM Packages

- `package-name@version` — [Why it's needed, what it provides]
- `another-package` — [Already in package.json / needs adding]

### Environment Variables

- `ENV_VAR_NAME` — [Purpose, default value, required/optional]
- `ANOTHER_VAR` — [Description and usage]

### External Services

- [Service name] — [What we need from it, any setup required]

---

## 7. Execution Plan

> **Single source of truth:** `/agentic-framework/deliver.md`
>
> Execute this plan using the delivery process defined in `/agentic-framework/deliver.md`.
> All phase definitions, entry gates, exit gates, checklists, and complete outputs are defined there.

```
Phase 1: Test Manifest     → Human approval required
Phase 2: Red State         → Human review required
Phase 3: Green State       → Human review required
Phase 4: Refactor          → Human decision required
Phase 5: Documentation     → Human sign-off required
```

**Invocation:** "Run Phase [N]" or "Execute Phase [N]: [Name]"

**Before invoking any phase:** Read `/agentic-framework/deliver.md` for the authoritative process.

---

## 8. Type Definitions

[If introducing new types or significant type changes]
```typescript
// src/types/[types-file-name].ts

export interface NewType {
	property: string;
	another_property: number;
}

export type UnionType = "option_a" | "option_b" | "option_c";
```

---

## 9. API Contracts

[If creating or modifying API endpoints, document the contract.]

### POST /api/tracks/:id/biography

**Request**: `{ biography: string, source?: string }`
**Success (200)**: `{ id: number, biography: string, updated_at: string }`
**Error (404)**: `{ error: string }`

---

### GET /api/search/artists

**Request**: Query params `?name=string&limit=number`
**Success (200)**: `{ artists: Artist[], total: number }`
**Error (400)**: `{ error: string, validation: Record<string, string> }`

---
---

## Phase Summary

See `/agentic-framework/deliver.md` for the complete delivery phase summary table and all phase definitions.

---