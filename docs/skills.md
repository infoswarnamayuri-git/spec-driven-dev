# Skills

Start with [`/spec-status`](skills/spec-status.md) to inspect your repository and see which stage or gate comes next, or invoke any stage skill directly.

## Start with project status

Inspect your repository's existing spec-driven artifacts without changing any files.

- [`/spec-status`](skills/spec-status.md) — Read-only status inspector & next-step router across all 4 gated stages.

## Stages 1–2: Discovery & Product Requirements

Clarify the business problem and lock down strictly sourced, testable requirements before any technical design begins.

- [`/grill-my-idea`](skills/grill-my-idea.md) — Conduct a one-question-at-a-time PM/BA interview and produce a validated `docs/project-idea.md`.
- [`/generate-prd`](skills/generate-prd.md) — Turn `docs/project-idea.md` into a strictly sourced, traceable `docs/prd.md` with `FR-#`, `NFR-#`, `US-#`, `Key User Journeys`, and `M1..Mn` vertical slices.

## Stage 3: Architecture, System Design & Standards

Make explicit architectural trade-offs, approve a visual System Design blueprint, and establish enforceable standards and CI gates.

- [`/architecture-and-standards`](skills/architecture-and-standards.md) — Generate `docs/adr/NNNN-*.md`, `docs/architecture/system-design.md`, `docs/standards/{testing,coding,security,git}.md`, `<100`-line `AGENTS.md`, and 6-gate CI configuration.

## Stage 4: Thin-Slice Implementation & Verification

Deliver one vertical-slice Milestone at a time with Zero-Decision planning, Write Allowlist boundaries, strict TDD, and fresh verification evidence.

- [`/implement-milestone`](skills/implement-milestone.md) — Plan (`docs/milestones/m#-plan.md`), implement via `RED -> GREEN -> REFACTOR`, and verify (`docs/milestones/m#-verification.md`) a single Milestone (`M#`).

## Post-Milestone Review

Perform a two-axis diff review against project standards, security rules, ADRs, System Design contracts, and `FR-#` / `AC-X.Y` requirements before merging or starting the next slice.

- [`/code-review`](skills/code-review.md) — Read-only two-axis review (`Standards & Security` vs. `Spec & Architecture`) with automatic `Baseline` and Write Allowlist delta detection.

---

See [Workflow & Quality Gates](workflow.md) for how the gates, validators, Goldfish reviews, and post-review iteration loop fit together.
