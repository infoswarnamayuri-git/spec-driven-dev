# Milestone [M#] Plan: [Milestone Title]

- **Milestone:** [M#]
- **Status:** [Draft | Approved | In Progress | Completed]
- **Date:** [YYYY-MM-DD]
- **Baseline:** [<40-char git SHA or INITIAL_COMMIT or NO_GIT>]
- **Branch:** [<branch-name>]
- **Source:** [docs/prd.md](../prd.md) (Section 11 — Milestones)
- **Governing Docs:** [AGENTS.md](../../AGENTS.md) | [docs/adr/](../adr/) | [docs/architecture/system-design.md](../architecture/system-design.md) | [docs/standards/](../standards/)

---

## 1. Scope & Traceability

- **Functional Requirements:** `FR-1`, `FR-2`
- **Non-Functional Requirements:** `NFR-1`
- **Governing ADRs:** `ADR-0001`
- **Out of Scope (deferred to later milestones):** None

---

## 2. Write Allowlist

Only files listed below may be created, modified, or deleted during this milestone (in addition to `docs/milestones/m#-plan.md` and `docs/milestones/m#-verification.md`).

### Create
- `path/to/new_file.ext`

### Modify
- `path/to/existing_file.ext`

### Delete
- None

---

## 3. Ordered Tasks

- [ ] **T1 — [Task Title]**
  - **Goal:** [Concrete, zero-decision outcome]
  - **Depends on:** None
  - **Traces to:** `FR-1`, `NFR-1` | `ADR-0001`
  - **Files:** `path/to/new_file.ext`, `path/to/existing_file.ext`
  - **Tests / Verification:**
    - **Happy path:** [Specific test file/function and assertion referencing `FR-1`]
    - **Non-happy path:** [Empty / Error / Boundary / Unauthorized / Offline test case]
    - *(Or `Manual/Device:` [Exact physical-device or manual verification steps if not unit-testable])*
  - **Done criteria:** [Exact `AGENTS.md` checks passing]
