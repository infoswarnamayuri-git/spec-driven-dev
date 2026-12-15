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

## Installation & Setup

Clone the repository first:

```bash
git clone https://github.com/sasi86/spec-driven-dev.git
```

### Antigravity

Copy the full plugin directory into your global Antigravity plugins folder:

- **macOS / Linux:**
  ```bash
  cp -r spec-driven-dev ~/.gemini/config/plugins/spec-driven-dev
  ```
- **Windows (PowerShell):**
  ```powershell
  Copy-Item -Recurse spec-driven-dev "$env:USERPROFILE\.gemini\config\plugins\spec-driven-dev"
  ```

The plugin loads automatically on the next turn.

### Claude Code

Claude Code natively discovers [Agent Skills](https://docs.anthropic.com/en/docs/claude-code/skills) from `~/.claude/skills/` (all projects) or `.claude/skills/` (current project only).

- **macOS / Linux (global):**
  ```bash
  mkdir -p ~/.claude/skills
  cp -r spec-driven-dev/skills/* ~/.claude/skills/
  ```
- **Windows PowerShell (global):**
  ```powershell
  New-Item -ItemType Directory -Force -Path "$env:USERPROFILE\.claude\skills"
  Copy-Item -Recurse spec-driven-dev\skills\* "$env:USERPROFILE\.claude\skills\"
  ```
- **Per-project:** Copy `spec-driven-dev/skills/*` into `<your-project>/.claude/skills/` instead.

Once installed, invoke any stage in Claude Code using `/grill-my-idea`, `/generate-prd`, `/architecture-and-standards`, or `/implement-milestone` (or describe what you want in natural language).

### Cursor

Cursor natively supports Agent Skills (`SKILL.md`) in `~/.cursor/skills/` (global), `.cursor/skills/` (per-project), or `.agents/skills/` (per-project).

- **macOS / Linux (global):**
  ```bash
  mkdir -p ~/.cursor/skills
  cp -r spec-driven-dev/skills/* ~/.cursor/skills/
  ```
- **Windows PowerShell (global):**
  ```powershell
  New-Item -ItemType Directory -Force -Path "$env:USERPROFILE\.cursor\skills"
  Copy-Item -Recurse spec-driven-dev\skills\* "$env:USERPROFILE\.cursor\skills\"
  ```
- **Per-project:** Copy `spec-driven-dev/skills/*` into `<your-project>/.cursor/skills/` (or `<your-project>/.agents/skills/`).

Once installed, restart Cursor (or open Agent chat) and trigger any stage with `/grill-my-idea`, `/generate-prd`, `/architecture-and-standards`, or `/implement-milestone`, or ask Cursor to run the workflow.

## License

This project is licensed under the [MIT License](LICENSE).
