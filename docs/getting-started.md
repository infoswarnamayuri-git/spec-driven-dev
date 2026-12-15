# Getting Started

`spec-driven-dev` is an open-source, gated 4-stage workflow plugin for AI coding assistants. It turns a rough idea or brainstorm into a validated Product Requirements Document, explicit Architecture Decision Records, a visual System Design blueprint, anti-fluff engineering standards, CI gates, and TDD-verified vertical slices—with **human sign-off** and **deterministic validation scripts** at every gate.

## Why Spec-Driven Development?

When you ask an AI coding assistant to jump straight from a prompt into application code, three failures happen reliably:

1. **Silent assumptions:** The assistant guesses unstated permissions, error handling, retention windows, or scale targets instead of asking.
2. **Scope & dependency drift:** Without explicit boundaries, a single task modifies unrelated files, pulls in unapproved libraries, or builds horizontal layers that never work end-to-end.
3. **Unverifiable claims:** "Tests pass" or "standards followed" means little without `FR-#` requirement traceability and fresh verification evidence on the final diff.

`spec-driven-dev` solves this by separating **what to build** from **how to build it**, pausing for your decisions at every transition, and backing every stage with a Python gate validator.

## Prerequisites

- A supported AI coding host: **Antigravity**, **Claude Code**, **Cursor**, or an [Agent Skills](https://agentskills.io)-compatible harness (see [Harnesses & Installation](harnesses.md)).
- **Python 3.10+** (standard library only—no `pip install` needed) to run the gate validators and `/spec-status`.
- **Git** (recommended) for baseline SHA tracking, branch discipline, and Write Allowlist diff checks during milestone verification.

## Pipeline at a Glance

```text
rough idea / brainstorm.md
   │
   ▼  /grill-my-idea         (Gate: Open questions == None -> READY_FOR_PRD)
docs/project-idea.md
   │
   ▼  /generate-prd          (Gate: 12. Gaps == None -> READY_FOR_ARCHITECTURE)
docs/prd.md
   │
   ▼  /architecture-and-standards  (Gate: User chooses every ADR & approves System Design)
docs/adr/ + docs/architecture/system-design.md + docs/standards/ + AGENTS.md + CI config
   │
   ▼  /implement-milestone   (Gate: Approved m#-plan.md + TDD + 5-Step Fresh Verification)
Tested vertical slice + docs/milestones/m#-verification.md
```

Use [`/spec-status`](skills/spec-status.md) at any time to inspect all four stages in a repository without modifying any files and see which command comes next.

## Project Artifact Layout

As you progress through the four stages, `spec-driven-dev` creates and maintains a traceable set of Markdown artifacts in your target repository:

```text
your-project/
├── AGENTS.md                              # <100-line AI working contract (1:1 parity with CI)
├── .github/workflows/ci.yml               # Or GitLab / CircleCI / Jenkins CI (6 required gates)
└── docs/
    ├── project-idea.md                    # Stage 1: Validated 11-section PM/BA discovery doc
    ├── prd.md                             # Stage 2: 12-section PRD with FR-# / NFR-# / US-# / M#
    ├── adr/
    │   ├── 0001-tech-stack.md             # Stage 3: Sequential ADRs across 7 categories
    │   └── ...
    ├── architecture/
    │   └── system-design.md               # Stage 3: Mermaid architecture, ERD, contracts & flows
    ├── standards/
    │   ├── testing.md                     # TEST-NN rules (requires FR-# linkage in tests)
    │   ├── coding.md                      # CODE-NN rules (strictness, lint, error taxonomy)
    │   ├── security.md                    # SEC-NN rules (validation, secrets, SAST, deps)
    │   └── git.md                         # GIT-NN rules (branches, commits, PR review policy)
    └── milestones/
        ├── m1-plan.md                     # Stage 4: Zero-Decision plan & Write Allowlist
        └── m1-verification.md             # Stage 4: Traceability matrix & fresh command evidence
```

## Choose Your Starting Point

- **Starting from a rough idea or brainstorm notes:** Run [`/grill-my-idea`](skills/grill-my-idea.md) and choose your preferred interview style (*With recommendations*, *Open-ended*, or *Hybrid*).
- **Already have an approved `docs/project-idea.md`:** Run [`/generate-prd`](skills/generate-prd.md) to produce a strictly sourced `docs/prd.md`.
- **Returning to an existing repo:** Run [`/spec-status`](skills/spec-status.md) (or `python <plugin-dir>/skills/spec-status/scripts/spec_status.py --root .`) to inspect existing artifacts, detect blockers, and get the exact next command.
- **Adding a milestone (`M2+`) or `v2` scope to an existing project:** See [Iterating After Milestone Review](workflow.md#iterating-after-milestone-review).
