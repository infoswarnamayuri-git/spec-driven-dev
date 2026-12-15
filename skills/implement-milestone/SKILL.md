---
name: implement-milestone
description: >-
  Plan and implement a single thin-vertical-slice Milestone from docs/prd.md following AGENTS.md, ADRs, and docs/standards/*. Use after architecture-and-standards is complete, or whenever the user asks to implement a milestone, build a slice, or turn PRD requirements into tested code.
---

# Implement Milestone

Deliver one Milestone (`M#`, thin vertical slice) from `docs/prd.md` with strict TDD, zero-decision planning, Write Allowlist boundaries, and fresh verification evidence.

## Before starting

1. **Load governing docs:** Read `AGENTS.md`, `docs/prd.md` (or the active versioned PRD such as `docs/prd-v2.md`), `docs/adr/*.md`, `docs/architecture/system-design.md`, and `docs/standards/{testing,coding,security,git}.md`.
   - If any prerequisite is missing, stop and tell the user which file is missing (suggesting `/generate-prd` or `/architecture-and-standards`).
2. **Check PRD `§12 Gaps`:** Inspect `12. Gaps` in the active PRD.
   - If any unresolved gap affects the target `M#` (or its `FR-#`/`NFR-#`), **halt**, list the gap(s), and ask the user to resolve them before planning or coding.
3. **Identify target Milestone & check existing plan:** If the user did not specify `M#`, list the Milestones from the active PRD §11 and ask which one to build.
   - Check if `docs/milestones/m#-plan.md` already exists: ask whether to **resume** the existing plan or **overwrite** it.
4. **Load implementation guide:** Read `references/implementation-guide.md` for the Two Iron Laws, Zero-Decision Planning, Write Allowlist, `FR-#` test linkage, `Manual/Device` handling, and Contradiction Auditing.

## Step 1: Slice Plan & Approval Gate

1. **Record Baseline & Branch:**
   - Capture the current git commit SHA (`git rev-parse HEAD`, or `INITIAL_COMMIT` if the repo has no commits yet, or `NO_GIT` if not a git repo) as `Baseline`.
   - Create or switch to the milestone/feature branch per `docs/standards/git.md`.
2. **Audit for contradictions:** Cross-check the active PRD (`docs/prd.md` or `docs/prd-vN.md`), `docs/adr/*.md`, `docs/architecture/system-design.md`, `docs/standards/*`, and `AGENTS.md` (`references/implementation-guide.md` §4). Halt and surface any conflict immediately.
3. **Author `docs/milestones/m#-plan.md`:** Use `assets/milestone-plan-template.md` and include:
   - **Scope & Traceability:** All `FR-#`, `NFR-#`, and `ADR-NNNN` IDs for `M#` (plus explicit `Out of Scope` items). If `M2+` requires extending `docs/architecture/system-design.md` with new entities or endpoints, propose the design update here for approval and include `docs/architecture/system-design.md` in the Write Allowlist.
   - **Write Allowlist:** Exact `Create`, `Modify`, and `Delete` file paths/globs.
   - **Dependency-ordered tasks (`T1..Tn`):** Following the **Zero-Decision Rule** (exact paths, signatures/behavior, `Traces to`, and both **Happy path** + **Non-happy path** test cases referencing `FR-#`, or explicit `Manual/Device:` steps for non-unit-testable items).
4. **Validate the plan:** Run:
   ```bash
   python <skill-dir>/scripts/validate_milestone.py plan docs/milestones/m#-plan.md --prd docs/prd.md --milestone M#
   ```
   *(Pass `--prd docs/prd-v2.md` if planning against a versioned PRD.)* Resolve any reported errors before presenting the plan.
5. **Optional Goldfish Readiness Review (subagent-only):** If requested by the user (or for complex milestones), spawn a subagent with **zero prior context** that reads **only** `docs/milestones/m#-plan.md`, the active PRD (`docs/prd.md` or `docs/prd-vN.md`), `docs/adr/*.md`, `docs/architecture/system-design.md`, and `docs/standards/*` to flag ambiguities, hidden decisions, missing non-happy-path cases, or Write Allowlist gaps.
6. **STOP.** Present the plan summary and wait for explicit user approval before writing any application code.

## Step 2: Execute (Strict TDD + Standards)

Mark `Status: In Progress` in `docs/milestones/m#-plan.md`, then execute each approved task `T1..Tn` in order:

1. **Strict TDD (`RED -> GREEN -> REFACTOR`):**
   - **RED:** Write or update tests referencing the task's `FR-#` / `NFR-#` IDs (per `docs/standards/testing.md`) and confirm they fail for the expected reason before writing production code. (For `Manual/Device`-only tasks, execute or prepare the documented verification checklist.)
   - **GREEN:** Write the minimal implementation to pass the tests, following `docs/standards/coding.md` and `docs/standards/security.md`.
   - **REFACTOR:** Clean up while keeping all tests green.
2. **Affected-scope checks:** Run the relevant `AGENTS.md` checks (tests, lint, type-check) for the task and confirm they pass.
3. **Update progress & commit:**
   - Check off the completed task (`- [x] **T# — ...**`) in `docs/milestones/m#-plan.md`.
   - If `docs/standards/git.md` specifies per-task commits, create a Conventional Commit referencing `M#` / `FR-#`.
4. **Halt on Drift:** If implementation requires touching a file outside the **Write Allowlist**, introducing an unapproved third-party dependency, changing the active PRD, altering an `ADR-NNNN`, or changing `docs/architecture/system-design.md` contracts/schemas, **stop immediately** and ask the user before proceeding.

## Step 3: Final Verification & Report

1. **5-Step Fresh Verification Gate:**
   1. Identify every required command from `AGENTS.md` (run/build, tests, changed-code coverage, lint, type-check) and `docs/standards/security.md` (dependency scan, SAST, secret scan).
   2. Execute every command **fresh on the final code** after all edits are complete—never rely on cached or prior-task results.
   3. Record exact commands, exit codes, and key output summaries.
   4. Confirm every `Manual/Device` item has an explicit status (`PASS` or `PENDING_MANUAL`) and non-empty evidence/instructions.
   5. Confirm zero unapproved files exist outside the **Write Allowlist** (`git diff --name-only <baseline>..HEAD` and `git status --porcelain`).
2. **Write `docs/milestones/m#-verification.md`:** Use `assets/verification-report-template.md`, filling in:
   - `Baseline` SHA
   - **Requirement Traceability Matrix** (every in-scope `FR-#` / `NFR-#` mapped to task, file, test/evidence, and `PASS`/`FAIL`)
   - **Scope & File Boundary Check**
   - **Fresh Verification Evidence**
   - **`Gate Verdict: READY_FOR_CODE_REVIEW`** (or **`BLOCKED`** if any check failed or drift remains unresolved)
3. **Finalize audit trail:**
   - Update `Status: Completed` in `docs/milestones/m#-plan.md`.
   - Commit `docs/milestones/m#-verification.md` alongside `docs/milestones/m#-plan.md` as an audit trail (per `docs/standards/git.md`).
4. **Validate verification & boundary:** Run:
   ```bash
   python <skill-dir>/scripts/validate_milestone.py verify docs/milestones/m#-plan.md --report docs/milestones/m#-verification.md --root . --base <baseline>
   ```
   Resolve any reported errors before handing off.
5. **Hand off:** Summarize delivered `FR-#`/`NFR-#` items, verification results, and `Gate Verdict`, and recommend running `/code-review <baseline>`.

## Iterating After Milestone Review

After `/code-review <baseline>` and stakeholder/product validation, feed findings forward without breaking requirement or audit traceability (`references/implementation-guide.md` §5):

- **In-scope fixes:** Address code-review or QA defects on the current milestone branch (updating `docs/milestones/m#-plan.md` and its Write Allowlist if new files are needed), then re-run the 5-Step Fresh Verification Gate and `validate_milestone.py verify`.
- **Next planned milestone (`M2+`, unchanged PRD):** Start `/implement-milestone` for the next `M#`, proposing any needed `docs/architecture/system-design.md` extensions in Step 1 (and adding `docs/architecture/system-design.md` to the Write Allowlist).
- **Evolved requirements (`v2` PRD):** Run `/grill-my-idea` or `/generate-prd` to produce `docs/prd-v2.md` (or update `docs/prd.md` with `Version: v2`). **Never reuse or renumber shipped `FR-#`/`NFR-#` IDs**—mark retired IDs `[Deprecated]` or `[Superseded by FR-X]` and append new IDs sequentially (`FR-N+1`, ...) so existing tests and prior `m#-verification.md` files remain valid.
- **Evolving architecture (`ADR-NNNN` / System Design):** Run `/architecture-and-standards` (or propose updates in Step 1) to append new sequential `docs/adr/NNNN-title.md` files (continuing from the highest `NNNN`; update replaced ADRs to `Status: Superseded by ADR-NNNN` without deleting or renumbering them), update `docs/architecture/system-design.md`, `docs/standards/*`, `AGENTS.md`, and CI config if needed, and run `validate_architecture.py` before planning the next slice (`--prd <active-prd-path>`).
