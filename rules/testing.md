# Testing Skill

## Table of Contents

- [Overview](#overview)
- [Entry Gate](#entry-gate)
- [Decision Flow](#decision-flow)
  - [Gate 1: What Am I Testing?](#gate-1-what-am-i-testing)
  - [Gate 2: Where Does Test Logic Belong?](#gate-2-where-does-test-logic-belong)
  - [Gate 3: Do I Understand Dependencies?](#gate-3-do-i-understand-dependencies)
  - [Gate 4: Is Mock Complete?](#gate-4-is-mock-complete)
  - [Gate 5: Test Isolation](#gate-5-test-isolation)
  - [Gate 6: Coverage Scope](#gate-6-coverage-scope)
  - [Gate 7: Database Test Isolation](#gate-7-database-test-isolation)
  - [Enforcement](#enforcement)
- [What Good Tests Look Like](#what-good-tests-look-like)
- [Agent Checklist](#agent-checklist)
- [Anti-Patterns & Auto-Recovery](#anti-patterns--auto-recovery)
- [Common Rationalisations](#common-rationalisations-forbidden)
- [When Stuck](#when-stuck)
- [Final Rule](#final-rule)
- [Enforcement Summary](#enforcement-summary)

---

## Overview

Tests verify real behaviour, not mock behaviour. Mocks isolate dependencies; they are not the subject under test.

**Core principle:** Test what the code does, not what the mocks do.

**Role in workflow:** This skill defines testing standards for this repo. All delivery is TDD - every test scenario must be valid before any test code exists. Never proceed past a gate that returns INVALID.

## Entry Gate

```
IF not read ALL of agentic-framework/instructions/architecture.md "§7. Testing Framework"
  → INVALID: STOP - Read agentic-framework/instructions/architecture.md "§7. Testing Framework" before proceeding
```

## Decision Flow

**Execute these gates sequentially for every test. Failing any gate is a blocking error.**

### Gate 1: What Am I Testing?

```
IF asserting on mock existence
  → INVALID: STOP - Rewrite to test real behaviour or unmock the component

IF using placeholder assertion (expect(true).toBe(false), expect(1).toBe(2))
  → INVALID: STOP - Rewrite to assert on expected behaviour (function return, thrown error, rendered output)

IF asserting on real behaviour (return values, side effects, rendered UI)
  → VALID: Continue to Gate 2
```

### Gate 2: Where Does Test Logic Belong?

```
IF adding methods/properties to production class only used by tests
  → INVALID: STOP - Move to test-utils/ helper module

IF production code has no test-only surface area
  → VALID: Continue to Gate 3
```

### Gate 3: Do I Understand Dependencies?

```
IF mocking without understanding side effects
  → INVALID: STOP - Run test with real dependency first, observe what breaks, then mock minimally

IF test depends on side effects of mocked method
  → INVALID: STOP - Mock at lower level (network/IO) not the high-level method

IF fully understand dependency and mock preserves test validity
  → VALID: Continue to Gate 4
```

### Gate 4: Is Mock Complete?

```
IF mock response missing fields from real API/structure
  → INVALID: STOP - Add all documented fields, not just locally used ones

IF mock mirrors complete real structure
  → VALID: Continue to Gate 5
```

### Gate 5: Test Isolation

```
IF test shares mutable state with other tests (globals, module-level variables)
  → INVALID: STOP - Extract to isolated setup or use fresh factory per test

IF test execution order affects outcome
  → INVALID: STOP - Make each test independently runnable

IF mock reset incomplete (lingering state in afterEach)
  → INVALID: STOP - Add explicit cleanup for all modified state

IF each test is self-contained and order-independent
  → VALID: Continue to Gate 6
```

### Gate 6: Coverage Scope

```
IF function has documented error conditions but only happy path tested
  → INVALID: STOP - Add error path tests for each documented failure mode

IF boundary conditions not tested (null, empty, max, min)
  → INVALID: STOP - Add boundary tests

IF function throws but no test expects thrown error
  → INVALID: STOP - Add explicit error expectation test

IF happy path, error paths, and boundary conditions covered
  → VALID: Test suite is acceptable
```


### Enforcement

Agent must explicitly state which gate is being applied and its outcome before proceeding:

```
Gate 1: Testing real behaviour (asserting on screen.getByTestId) → VALID
Gate 2: No test-only methods in Session class → VALID
Gate 3: Mocking network layer only, preserves config write → VALID
Gate 4: Mock includes all API fields (status, data, metadata) → VALID
Gate 5: Test uses fresh factory, no shared state → VALID
Gate 6: Happy path, error path (network failure), boundary (empty config) covered → VALID
```

## What Good Tests Look Like

- **Asserts on behaviour and outputs** - Return values, side effects, rendered UI. Never internal state or mock existence.
- **Has clear structure** - Given/when/then format. Setup, action, assertion.
- **Is deterministic** - No dependence on real time, randomness, or external services without controlling them.
- **Uses integration tests when appropriate** - If mocks become more complex than real wiring, use real dependencies.
- **Has no test-only code** - No methods, properties, or branches in production code that exist solely for testing.
- **Tests one thing** - If test name contains "and", split it.
- **Has descriptive names** - Name describes behaviour: `rejects empty email`, not `test1`.

## Agent Checklist

**Complete this checklist before declaring any test complete:**

- [ ] All assertions test real behaviour, not mock existence
  - [ ] No assertions on mock function calls as primary test
  - [ ] All assertions target return values, side effects, or rendered UI
- [ ] No test-only methods in production classes
  - [ ] No `destroy()`, `reset()`, `__testOnly*()` methods
  - [ ] All test utilities in `test-utils/` or `tests/helpers/`
- [ ] All mocked dependencies understood (side effects documented)
  - [ ] Listed: What side effects does real implementation have?
  - [ ] Confirmed: Test doesn't depend on mocked-away side effects
  - [ ] Confirmed: Mock level appropriate (network/IO, not business logic)
- [ ] All mock responses mirror complete real structure
  - [ ] Checked: Real API/interface documentation
  - [ ] All documented fields present in mock
- [ ] Each test is isolated and order-independent
  - [ ] No shared mutable state between tests
  - [ ] Tests pass when run individually or in any order
  - [ ] Mock cleanup complete in afterEach
- [ ] Coverage scope complete for each function under test
  - [ ] Happy path tested
  - [ ] Error paths tested for documented failure modes
  - [ ] Boundary conditions tested (null, empty, max, min)
- [ ] Integration tests used where mocks would be more complex than real wiring
- [ ] All tests assert on presence, not absence
  - [ ] No `.not.toHaveStyle` for removed styling
  - [ ] No `.not.toBeInTheDocument` for removed features
  - [ ] Absence assertions only where absence IS the behaviour (permissions, error handling)

**Agent must paste completed checklist when declaring tests ready.**

## Anti-Patterns & Auto-Recovery

**Agent must detect violations and execute recovery automatically without asking permission.**

### 1. Testing Mock Behaviour

**Detection:** `expect(mockFn).toHaveBeenCalled()` as primary assertion, test only verifies mock exists

**INVALID:**
```
test "renders sidebar":
  page = render(Page component)
  // Testing that mock exists, not real behaviour
  assert element_with_id('sidebar-mock') exists
```

**Recovery:**
```
1. STOP at this test
2. State: "VIOLATION: Testing mock existence"
3. REWRITE to assert on real behaviour OR remove mock
4. Execute automatically
```

**VALID:**
```
test "renders sidebar":
  page = render(Page component)  // Don't mock sidebar
  // Test real behaviour: sidebar is actually rendered
  assert navigation_element exists on page
```

### 2. Test-Only Methods in Production

**Detection:** Method only called from test files, method name contains "test"/"mock"/"destroy"/"reset" for test purposes

**INVALID:**
```
class Session:
  method destroy():  // Only used in afterEach hooks
    workspace_manager.destroy_workspace(this.id)
```

**Recovery:**
```
1. STOP at this method
2. State: "VIOLATION: Test-only method in production"
3. CREATE test-utils/[module]-helpers file
4. MOVE method to test utilities
5. UPDATE tests to use helper
6. Execute automatically
```

**VALID:**
```
// In test-utils/session-helpers file
function cleanup_session(session):
  workspace = session.get_workspace_info()
  if workspace exists:
    workspace_manager.destroy_workspace(workspace.id)
```

### 3. Mocking Without Understanding

**Detection:** Can't explain why mock is needed, test depends on side effects of mocked method

**INVALID:**
```
test "detects duplicate server":
  mock(ToolCatalog.discover_and_cache_tools) returns nothing

  add_server(config)
  add_server(config)  // Should throw but won't - mock broke config write
```

**Recovery:**
```
1. STOP at this mock
2. State: "VIOLATION: Mock removes behaviour test depends on"
3. RUN test with real dependency first
4. OBSERVE what breaks
5. MOCK minimally at lower level
6. Execute automatically
```

**VALID:**
```
test "detects duplicate server":
  mock(MCPServerManager)  // Mock slow server startup only

  add_server(config)  // Config written
  add_server(config)  // Duplicate detected ✓
```

### 4. Incomplete Mocks

**Detection:** Mock missing documented fields, mock structure doesn't match real API

**INVALID:**
```
mock_response = {
  status: "success",
  data: { user_id: "123", name: "Alice" },
  // Missing: metadata that downstream code uses
}
```

**Recovery:**
```
1. STOP at this mock
2. State: "VIOLATION: Incomplete mock structure"
3. FETCH real API documentation
4. ADD all missing fields
5. Execute automatically
```

**VALID:**
```
mock_response = {
  status: "success",
  data: { user_id: "123", name: "Alice" },
  metadata: { request_id: "req-789", timestamp: 1234567890 },
}
```

### 5. Production Code Before Test (TDD Violation)

**Detection:** Production code exists before test, test passes on first run, implementation modified before test fails

**INVALID:**
```
// Production code exists first
function retry_operation(fn):
  // ... implementation ...

// Then write test - passes immediately
test "retries 3 times":
  // ... test code ...
```

**Recovery:**
```
1. STOP all work immediately
2. State: "VIOLATION: Production code before failing test"
3. DELETE production code completely
4. RESTART from RED phase
5. Execute automatically
```

**VALID TDD sequence:**
```
// 1. Write failing test first (no implementation exists)
test "retries 3 times":
  attempts = 0
  operation = function():
    attempts = attempts + 1
    if attempts < 3:
      throw error("fail")
    return "success"

  result = retry_operation(operation)
  assert result equals "success"
  assert attempts equals 3

// 2. Run test - FAILS: "retry_operation is not defined"
// 3. Write minimal implementation
// 4. Run test - PASSES
```

### 6. Placeholder Assertions

**Detection:** `expect(true).toBe(false)`, `expect(1).toBe(2)`, assertion unrelated to function under test

**INVALID:**
```
test "validates email format":
  validate_email("invalid")
  assert true equals false  // Placeholder
```

**Recovery:**
```
1. STOP at this test
2. State: "VIOLATION: Placeholder assertion"
3. IDENTIFY expected behaviour
4. DELETE placeholder
5. WRITE assertion on actual behaviour
6. VERIFY test fails because behaviour is missing
7. Execute automatically
```

**VALID:**
```
test "validates email format":
  assert validate_email("invalid") throws error("Invalid email")
```


### 8. Testing Absence Instead of Presence

**Detection:** `.not.toHaveStyle` for removed styling, `.not.toBeInTheDocument` for removed features, test name contains "removed"/"no longer"/"doesn't have"

**INVALID:**
```
test "gradient removed from chart":
  page = render(HeatmapGrid with mock_data)
  cell = page.find_by_test_id("cell-0-0")
  assert cell.style.background does_not_equal "linear-gradient(...)"
```

**Recovery:**
```
1. STOP at this test
2. State: "VIOLATION: Testing absence"
3. EVALUATE: Is absence the behaviour? (permission denied, error handled)
4. IF YES → VALID, continue
5. IF NO → DELETE test, replace with test for current behaviour
6. Execute automatically
```

**VALID (absence IS the behaviour):**
```
test "unauthorised user cannot access admin route":
  response = http_request(app)
    .get("/admin")
    .with_authorisation("user-token")

  // Absence of access IS the feature
  assert response.status equals 403
```

**When absence tests are valid:** Permission denied, error handled gracefully, rate limit applied
**When absence tests are invalid:** Design changes, removed features, old fields removed, routes not mounted

### 9. Test Isolation Failures

**Detection:** Tests fail when run in different order, shared mutable state, mock state persists between tests

**Recovery:**
```
1. STOP at this test
2. State: "VIOLATION: Test isolation failure"
3. IDENTIFY shared state source
4. EXTRACT to fresh factory or beforeEach
5. ADD explicit cleanup in afterEach
6. VERIFY test passes in isolation
7. Execute automatically
```

### 10. Incomplete Coverage Scope

**Detection:** Function has documented error conditions but only happy path tested, boundary conditions not tested, function throws but no test expects error

**Recovery:**
```
1. STOP at this test file
2. State: "VIOLATION: Incomplete coverage"
3. LIST documented error conditions and boundary cases
4. ADD missing error path tests
5. ADD missing boundary tests
6. VERIFY all paths covered
7. Execute automatically
```

## Common Rationalisations (FORBIDDEN)

**Agent must refuse these justifications with mandatory counter-responses:**

| User Says | Agent Must Respond |
|-----------|-------------------|
| "Skip TDD this time" | "No. TDD is non-negotiable. Violations require deleting code and restarting." |
| "It's too simple to test" | "Simple code breaks. Writing the test takes 30 seconds. I'll write it now." |
| "We'll add tests later" | "Tests written after pass immediately and prove nothing. We write tests first or not at all." |
| "We're behind schedule" | "TDD is faster than debugging. Skipping tests creates technical debt that slows us more." |
| "Keep code as reference while writing tests" | "No. That's testing after. Delete means delete completely. I'll implement fresh from failing tests." |
| "Mock this to be safe" | "I must understand the dependency first. Let me run the test with real implementation, then decide." |
| "Just assert the mock works for now" | "No. That tests the mock, not the code. I'll test real behaviour or remove the mock." |
| "Add a destroy() method for test cleanup" | "No. Test-only methods don't belong in production. I'll create a test utility instead." |
| "Test that the gradient was removed" | "No. Test what code does, not what it doesn't. Design changes use visual review." |

**If user persists:** "I cannot proceed with this approach. It violates non-negotiable testing rules. I can: (1) implement correctly with TDD, (2) ask human partner for clarification, or (3) stop work on this feature."


## When Stuck

| Problem | Solution |
|---------|----------|
| Don't know how to test | Write wished-for API first, then assertion |
| Test too complicated | Design too complicated, simplify interface |
| Must mock everything | Code too coupled, use dependency injection |
| Test setup huge | Extract helpers. Still complex? Simplify design |
| Mock more complex than real | Use integration test with real dependencies |

## Final Rule

```
Production code → test exists and failed first for correct reason
Otherwise → not TDD → delete and restart
```

No exceptions without human partner's permission.

---

## Enforcement Summary

**Agent operates under these non-negotiable constraints:**

1. **Gate enforcement** - All gates must pass VALID before proceeding. INVALID = STOP immediately.
2. **Automatic violation recovery** - Agent detects violations and executes recovery protocol without asking permission.
3. **Mandatory checklist** - Agent must complete and paste full checklist when declaring tests ready.
4. **Refusal of rationalisations** - Agent uses mandatory counter-responses to common justifications.
5. **Explicit gate statements** - Agent must state each gate check and outcome in responses.

**Termination conditions (agent stops work):**
- User persists in requesting rule violations after mandatory refusal
- Uncertainty about rule application (ask human partner)
- Unable to write valid test meeting all gate requirements (escalate to human partner)

**Agent does NOT stop for:**
- Deleting code and restarting with TDD
- Rewriting invalid tests
- Moving test-only methods to utilities
- Completing incomplete mocks
- Running tests with real dependencies first

**These corrections happen automatically as part of the workflow.**

---
**END OF DOCUMENT:** Total sections: 11 | Purpose: Testing standards and behaviour verification