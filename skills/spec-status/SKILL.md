---
name: spec-status
description: >-
  Inspect the repository's spec-driven artifacts (docs/project-idea*.md, docs/prd*.md,
  docs/adr/, docs/architecture/system-design.md, docs/standards/, AGENTS.md, CI config,
  and docs/milestones/) to report current stage status, blockers, and the next recommended
  skill or gate. Use when returning to a project, asking "where am I?", "what's next?",
  or checking pipeline readiness without editing files.
---

# Spec Status

Read-only routing helper that inspects the repository's spec-driven artifacts across all 4 gated stages and tells the user which gate or slash command comes next.

## Workflow

1. **Run the status inspector:**
   ```bash
   python <skill-dir>/scripts/spec_status.py --root .
   ```
   *(Pass `--ci-path <path>` if the project stores CI config in a non-standard location, or `--json` for structured output.)*
2. **Present the stage summary:** Show the status of:
   - Stage 1: `docs/project-idea*.md` (`READY_FOR_PRD` vs. `BLOCKED_BY_OPEN_QUESTIONS` / missing)
   - Stage 2: `docs/prd*.md` (`READY_FOR_ARCHITECTURE` vs. `HAS_OPEN_GAPS` / missing) and detected milestones (`M1..Mn`)
   - Stage 3: `docs/adr/`, `docs/architecture/system-design.md`, `docs/standards/*`, `AGENTS.md`, and CI gates
   - Stage 4: `docs/milestones/m#-plan.md` and `m#-verification.md` status/verdict per milestone
3. **Recommend the exact next action:** Point the user to the next skill (`/grill-my-idea`, `/generate-prd`, `/architecture-and-standards`, `/implement-milestone M#`, or `/code-review <baseline>`) and list any blockers preventing the next gate.

## Rules

- **Read-only:** Never edit files, resolve open questions/gaps, or start implementing code during `/spec-status`.
- **Honor gates:** Never recommend skipping an incomplete or blocked gate.
