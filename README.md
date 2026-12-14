# Spec-Driven Development (`spec-driven-dev`)

A gated, 4-stage Antigravity plugin that takes a project from rough brainstorm to tested, standards-compliant code—with human sign-off and strict requirement traceability at every step.

## Pipeline Overview

```text
rough idea / brainstorm.md
   │
   ▼  /grill-my-idea
docs/project-idea.md                 (Gate: Open questions == None)
   │
   ▼  /generate-prd
docs/prd.md                          (Gate: Gaps resolved; numbered FR-# / NFR-#)
   │
   ▼  /architecture-and-standards
docs/adr/ + docs/standards/ +        (Gate: User chooses every ADR)
AGENTS.md + CI config
   │
   ▼  /implement-milestone
Tested vertical-slice implementation (Gate: User approves task plan; TDD + AGENTS.md checks)
```

## Included Skills

| Skill | Purpose | Output |
| :--- | :--- | :--- |
| `grill-my-idea` | PM/BA one-question-at-a-time discovery interview (user-chosen style: with recommendations, open-ended, or hybrid; as-is vs. to-be process; validation gate) | `docs/project-idea.md` |
| `generate-prd` | Strictly sourced PRD with testable `FR-#` / `NFR-#` IDs and explicit `Gaps` | `docs/prd.md` |
| `architecture-and-standards` | Tradeoff-backed ADR options, traceable standards, lean `AGENTS.md`, and CI gates | `docs/adr/`, `docs/standards/`, `AGENTS.md`, CI |
| `implement-milestone` | Thin-vertical-slice task planning and TDD execution with `FR-#` test linkage | Tested code + verification report |

## Installation (Local / Manual)

Copy this directory into your global Antigravity plugins folder:

- **macOS / Linux:** `~/.gemini/config/plugins/spec-driven-dev/`
- **Windows:** `%USERPROFILE%\.gemini\config\plugins\spec-driven-dev\`

The plugin loads automatically on the next turn.
