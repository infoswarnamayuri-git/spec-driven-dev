# Installation & Host Setup

`spec-driven-dev` follows the open [Agent Skills](https://agentskills.io) format (`SKILL.md` + `references/` + `assets/` + `scripts/`). Always install the **entire** skill directories (not just `SKILL.md`) so the assistant can read templates, reference guides, and run the Python validators.

## Prerequisites

- **Python 3.10+** available on `PATH` as `python` (all validators use the Python standard library only).
- **Git** available on `PATH` (used in Stage 4 to capture the `Baseline` commit SHA and verify the Write Allowlist against `git diff` and `git status`).

## Install by Host

Clone the repository first:

```bash
git clone https://github.com/sasi86/spec-driven-dev.git
```

### Antigravity

Copy the full plugin directory into your global Antigravity plugins folder:

- **macOS / Linux:**
  ```bash
  mkdir -p ~/.gemini/config/plugins
  cp -r spec-driven-dev ~/.gemini/config/plugins/spec-driven-dev
  ```
- **Windows (PowerShell):**
  ```powershell
  New-Item -ItemType Directory -Force -Path "$env:USERPROFILE\.gemini\config\plugins"
  Copy-Item -Recurse -Force spec-driven-dev "$env:USERPROFILE\.gemini\config\plugins\spec-driven-dev"
  ```

The plugin loads automatically on the next turn. Invoke skills via `/spec-status`, `/grill-my-idea`, `/generate-prd`, `/architecture-and-standards`, or `/implement-milestone` (or via natural language).

### Claude Code

Claude Code discovers [Agent Skills](https://docs.anthropic.com/en/docs/claude-code/skills) from `~/.claude/skills/` (global) or `.claude/skills/` (per-project):

- **macOS / Linux (global):**
  ```bash
  mkdir -p ~/.claude/skills
  cp -r spec-driven-dev/skills/* ~/.claude/skills/
  ```
- **Windows (PowerShell, global):**
  ```powershell
  New-Item -ItemType Directory -Force -Path "$env:USERPROFILE\.claude\skills"
  Copy-Item -Recurse -Force spec-driven-dev\skills\* "$env:USERPROFILE\.claude\skills\"
  ```
- **Per-project:** Copy `spec-driven-dev/skills/*` into `<your-project>/.claude/skills/`.

Invoke any stage in Claude Code using `/spec-status`, `/grill-my-idea`, `/generate-prd`, `/architecture-and-standards`, `/implement-milestone`, or `/code-review`.

### Cursor

Cursor discovers Agent Skills (`SKILL.md`) in `~/.cursor/skills/` (global), `.cursor/skills/` (per-project), or `.agents/skills/` (per-project):

- **macOS / Linux (global):**
  ```bash
  mkdir -p ~/.cursor/skills
  cp -r spec-driven-dev/skills/* ~/.cursor/skills/
  ```
- **Windows (PowerShell, global):**
  ```powershell
  New-Item -ItemType Directory -Force -Path "$env:USERPROFILE\.cursor\skills"
  Copy-Item -Recurse -Force spec-driven-dev\skills\* "$env:USERPROFILE\.cursor\skills\"
  ```
- **Per-project:** Copy `spec-driven-dev/skills/*` into `<your-project>/.cursor/skills/` or `<your-project>/.agents/skills/`.

Restart Cursor (or open Agent chat) and trigger any stage with `/spec-status`, `/grill-my-idea`, `/generate-prd`, `/architecture-and-standards`, `/implement-milestone`, or `/code-review`.

### Other Agent Skills Hosts (Codex, etc.)

Any assistant that supports the Agent Skills directory convention (such as `.agents/skills/`) can load `spec-driven-dev/skills/*`. Copy the skill folders into your host's skills directory and invoke them by skill name or natural language.

## Host Capability Notes

| Capability | Requirement | Notes |
| :--- | :--- | :--- |
| **Core 4-stage pipeline & `/spec-status`** | File read/write + shell command execution | Works across Antigravity, Claude Code, Cursor, and Codex. |
| **Deterministic gate validators** | Python 3.10+ (`python`) | Runs offline with zero third-party packages. |
| **Write Allowlist git boundary check** | `git` CLI in a git repo | Falls back with a warning if the project is not yet a git repository (`NO_GIT`) or has no commits (`INITIAL_COMMIT`). |
| **Optional Goldfish & parallel `/code-review` subagents** | Host support for spawning isolated subagents | Used optionally in `/generate-prd`, `/implement-milestone`, and `/code-review`. Hosts without subagents still run all human gates, Python scripts, and two-axis review passes sequentially. |
