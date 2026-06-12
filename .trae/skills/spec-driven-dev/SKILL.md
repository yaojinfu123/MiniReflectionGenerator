---
name: "spec-driven-dev"
description: "Spec-driven development workflow with 6 phases: spec, plan, checklist, coding, testing, acceptance. Invoke when starting a new feature or project that requires structured development process."
---

# Spec-Driven Development

A structured, phase-gated development workflow that ensures every feature is fully specified, planned, and verified before code is written.

## Core Principles

- **One question at a time** — Focus on a single question each turn
- **Prefer multiple choice** — Easier to answer than open-ended questions
- **Section-by-section approval** — Present each section, confirm before continuing
- **Progressive refinement** — Each document builds on the previous one, adding detail incrementally
- **YAGNI iron law** — Only design and implement what the spec mentions
- **Complete each section** — Submit for approval only when all content is ready
- **Evidence before conclusions** — Run verification first, then report results
- **Focus on behavior description** — Spec and checklist describe what the system does

## Danger Signals

When these thoughts arise, stop — you are looking for excuses to skip the process:

| Thought | Reality |
|---------|---------|
| "This is too simple, no spec needed" | Simpler projects have more unexamined assumptions |
| "I'll just write code directly" | HARD GATE: All four documents must pass before coding |
| "The spec is obvious, skip to plan" | "Obvious" means unverified — write it out for user confirmation |
| "I'll fill in the checklist after finishing" | The checklist determines what to do — must be designed before coding |
| "Tests pass, so there's no problem" | Tests verify code; checklists verify requirements |
| "It should be fine" | Run it. Get evidence before concluding |
| "I know what the user wants" | Ask. One question at a time |

---

## Phase 1: Spec

### Flow
1. Clarify the project/feature goal with the user
2. Write the spec document, covering:
   - **Background & Goal**: Why this exists, what problem it solves
   - **Scope**: What is included and explicitly excluded
   - **Functional Requirements**: What the system does (behavioral description)
   - **Non-Functional Requirements**: Performance, security, compatibility, etc.
   - **Constraints & Assumptions**: Technical constraints, external dependencies
   - **Open Questions**: Unresolved items needing user input
3. Present spec section by section for user approval
4. Only proceed to Phase 2 after full spec approval

### Rules
- Describe **what** the system does, not **how**
- Use precise, unambiguous language
- Every requirement must be verifiable
- Mark assumptions explicitly — don't hide them

---

## Phase 2: Plan

### Flow
1. Based on the approved spec, write the implementation plan:
   - **Architecture Overview**: Module structure, data flow, key decisions
   - **Task Breakdown**: Ordered list of implementation tasks with dependencies
   - **File Change List**: Which files to create/modify/delete
   - **Risk Assessment**: Potential issues and mitigation strategies
2. Present plan for user approval
3. Only proceed to Phase 3 after full plan approval

### Rules
- Every plan item must trace back to a spec requirement
- No gold-plating — only plan what the spec requires
- Identify dependencies between tasks explicitly

---

## Phase 3: Checklist

### Flow
1. Based on the spec and plan, write the verification checklist:
   - **Functional Checks**: Each functional requirement has a corresponding verification item
   - **Non-Functional Checks**: Performance, security, compatibility checks
   - **Edge Cases**: Boundary conditions and error scenarios
   - **Integration Checks**: How components work together
   - For each item, specify:
     - Description of what to verify
     - Verification method (manual test, automated test, command, observation)
     - Expected result
2. Present checklist for user approval
3. Only proceed to Phase 4 after full checklist approval

### Rules
- Every spec requirement must have at least one checklist item
- Checklist items must be independently verifiable
- Verification methods must be concrete and reproducible

---

## Phase 4: Coding

### Flow
1. Implement according to the approved plan
2. Follow the task order from the plan
3. After completing each task:
   - Run available checks (lint, type-check, etc.)
   - Verify the task meets its corresponding spec requirement
4. Only proceed to Phase 5 after all coding tasks are complete

### Rules
- **HARD GATE**: Only start coding after spec, plan, and checklist are all approved
- Only implement what the spec and plan specify
- If you discover spec gaps during coding, go back to Phase 1 — don't improvise
- Commit incrementally with clear messages

---

## Phase 5: Testing

### Flow
1. Execute the verification checklist:
   - Run each verification method
   - Record actual results and evidence (command output, observed behavior)
   - Mark pass/fail
2. For failing items:
   - Investigate root cause
   - Fix the issue
   - Re-verify
3. Only proceed to Phase 6 after all checklist items pass

### Rules
- **Evidence before conclusions** — Run the test, see the output, then report
- Report **actual results**, not expected results
- A failing item is not shameful — it means the checklist is working

---

## Phase 6: Acceptance

### Flow
1. Read the checklist
2. Execute each item:
   - Run the verification method
   - Record actual results and evidence (command output, observed behavior)
   - Mark pass/fail
3. For failing items: fix, re-verify, report
4. Present the final acceptance report to the user

### Acceptance Report Format

```
## Acceptance Report
### Passed (N/M)
- [x] Item 1 — Evidence: ...
- [x] Item 2 — Evidence: ...

### Failed (if any)
- [ ] Item 3 — Expected: X, Actual: Y, Fix plan: ...

### End-to-End
- [x] Scenario 1 — Result: ...
```

### Rules
- **Evidence before conclusions** — Run commands, see output, then report
- Report **actual results**, not expected results
- A failing item is not shameful — it means the checklist is working. Fix and re-run.

---

## Phase Gate Summary

| Phase | Gate | Must Complete Before Next |
|-------|------|--------------------------|
| 1. Spec | User approves spec | Full spec document approved |
| 2. Plan | User approves plan | Full plan document approved |
| 3. Checklist | User approves checklist | Full checklist document approved |
| 4. Coding | All tasks implemented | All plan tasks completed |
| 5. Testing | All items pass | All checklist items verified |
| 6. Acceptance | User accepts report | Final report presented and approved |

**No phase may be skipped. No phase may be started before the previous phase's gate is passed.**
