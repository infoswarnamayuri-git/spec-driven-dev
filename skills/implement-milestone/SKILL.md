---
name: implement-milestone
description: >-
  Plan and implement a single thin-vertical-slice Milestone from docs/prd.md following AGENTS.md, ADRs, and docs/standards/*. Use after architecture-and-standards is complete, or whenever the user asks to implement a milestone, build a slice, or turn PRD requirements into tested code.
---

# Implement Milestone

Deliver one Milestone (thin vertical slice) from `docs/prd.md` with strict traceability to `FR-#` / `NFR-#` requirements, ADRs, and engineering standards.

## Before starting

1. **Load governing docs:** Read `AGENTS.md`, `docs/prd.md`, relevant `docs/adr/*.md`, and `docs/standards/*` (`testing.md`, `coding.md`, `security.md`, `git.md`).
   - If `docs/prd.md`, `AGENTS.md`, or `docs/standards/*` are missing, stop and tell the user which prerequisite is missing (suggesting `/generate-prd` or `/architecture-and-standards`).
2. **Identify the target Milestone:** If the user did not specify which Milestone to implement, list the Milestones from `docs/prd.md` and ask which one to build.

## Step 1: Slice Plan

1. Break the chosen Milestone into small, ordered tasks.
2. Map each task to:
   - Target `FR-#` / `NFR-#` IDs
   - Governing `ADR-NNNN` decisions
   - Files and tests to create or update
3. Flag any newly discovered PRD gaps or ADR conflicts—never resolve them silently.
4. **STOP.** Wait for the user to approve the task plan before writing code.

## Step 2: Execute (TDD + Standards)

For each approved task in order:
1. **Tests first:** Write or update tests referencing the `FR-#` IDs, following `docs/standards/testing.md`.
2. **Minimal implementation:** Write the code to satisfy the tests, following `docs/standards/coding.md` and `docs/standards/security.md`.
3. **Verify locally:** Run all commands required by `AGENTS.md` (tests, coverage on changed code, lint, type-check) and confirm they pass.
4. Follow `docs/standards/git.md` for branching/commits if requested.

## Rules

- **One slice at a time:** Implement only the approved Milestone; do not pull in future milestones.
- **No silent drift:** If implementation reveals a needed change to `docs/prd.md` or an `ADR`, stop and ask the user before proceeding.
- **Evidence over claims:** Only report checks as passing after running them on the final code.

## After completing

- Summarize the `FR-#` / `NFR-#` items delivered, files changed, and exact verification results (tests, coverage, lint, types).
- Suggest running `/code-review` before merging.
