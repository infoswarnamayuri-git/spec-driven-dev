<p align="center">
  <img src="assets/logo.svg" width="84" height="84" alt="Spec-Driven Development">
</p>

<h1 align="center">Spec-Driven Development (<code>spec-driven-dev</code>)</h1>

<p align="center">
  From rough idea to traced, TDD-verified code—with human sign-off and deterministic gates at every step.
</p>

<p align="center">
  <a href="#install">Install</a> &ensp;·&ensp;
  <a href="#quickstart">Quickstart</a> &ensp;·&ensp;
  <a href="docs/getting-started.md">Documentation</a> &ensp;·&ensp;
  <a href="docs/skills.md">Skills</a> &ensp;·&ensp;
  <a href="CONTRIBUTING.md">Contributing</a> &ensp;·&ensp;
  <a href="LICENSE">License</a>
</p>

<p align="center">
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-blue.svg" alt="License: MIT"></a>
  <img src="https://img.shields.io/badge/Python-3.10%2B-3776AB.svg" alt="Python 3.10+">
  <a href="https://agentskills.io"><img src="https://img.shields.io/badge/Agent%20Skills-Compatible-34D399.svg" alt="Agent Skills Compatible"></a>
</p>

<br>

`spec-driven-dev` is an open-source, gated 4-stage [Agent Skills](https://agentskills.io) plugin for **Antigravity**, **Claude Code**, **Cursor**, and compatible AI coding hosts.

Instead of letting an assistant jump straight from a vague prompt into unreviewed code, `spec-driven-dev` separates **discovery**, **product requirements**, **architecture & system design**, and **vertical-slice implementation** into explicit human-approved gates backed by zero-dependency Python validators.

- **You** choose every product scope boundary, architectural trade-off, and milestone approval.
- **The assistant** interviews one question at a time, enforces anti-fluff standards, writes Zero-Decision plans within a strict **Write Allowlist**, and builds via `RED -> GREEN -> REFACTOR` TDD.
- **Deterministic validators** (plus optional zero-context **Goldfish** subagent reviews) verify structure, `FR-#` / `NFR-#` / `ADR-NNNN` traceability, CI parity, and fresh verification evidence before any milestone is marked ready for code review.

> **Returning to an existing repo?** Run [`/sdd-status`](docs/skills/sdd-status.md) (or `python <plugin-dir>/skills/sdd-status/scripts/spec_status.py --root .`) to inspect `docs/project-idea*.md`, `docs/prd*.md`, `docs/adr/`, `docs/architecture/system-design.md`, and `docs/milestones/` and see which gate comes next.

## Workflow Walkthrough

<p align="center">
  <video src="https://github.com/sasi86/spec-driven-dev/releases/download/v2.0.0/spec-driven-dev-promo.mp4" poster="assets/promo-poster.png" controls preload="metadata" width="860"></video>
</p>

## Pipeline Overview

```text
rough idea / brainstorm.md
   │
   ▼  /sdd-discover
docs/project-idea.md                 (Gate: Open questions == None -> READY_FOR_PRD)
   │
   ▼  /sdd-prd
docs/prd.md                          (Gate: 12. Gaps == None -> READY_FOR_ARCHITECTURE)
   │
   ▼  /sdd-architecture
docs/adr/ + docs/architecture/system-design.md +  (Gate: User chooses every ADR
docs/standards/ + AGENTS.md + CI config            & approves System Design)
   │
   ▼  /sdd-implement
Tested vertical-slice implementation (Gate: Approved m#-plan.md + TDD + 5-Step Fresh Verification)
   │
   ▼  /sdd-code-review
Two-axis review verdict              (Standards & Security vs. Spec & Architecture)
```

## How It Works

| Component | Context | Responsibility |
| :--- | :--- | :--- |
| **Stage skills** | Your project files, approved upstream artifacts, and conversation | Interview, structure specs, propose ADR options, and implement one `M#` slice at a time. |
| **Gate validators** | Deterministic Python 3.10+ scripts (stdlib only) | Verify section order, zero placeholders, sequential IDs, `FR-#` linkage, `<100`-line `AGENTS.md`, 6 CI gates, and git Write Allowlist boundaries. |
| **Optional Goldfish reviews** | Isolated subagent reading *only* the written spec (zero chat history) | Surface hidden assumptions, untestable wording, missing non-happy-path states, or plan ambiguities in `/sdd-prd` and `/sdd-implement`. |
| **You** | Your goals, constraints, and domain judgment | Answer discovery questions, pick every ADR, approve System Design and milestone plans, and decide when scope evolves to `v2`. |

## Install

Install the **complete** plugin or skill directories so each skill can read its templates, reference guides, and Python validator scripts. Requires **Python 3.10+** (standard library only) and **Git**.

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

The plugin loads automatically on the next turn.

### Claude Code

Claude Code natively discovers [Agent Skills](https://docs.anthropic.com/en/docs/claude-code/skills) from `~/.claude/skills/` (all projects) or `.claude/skills/` (current project only):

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
- **Per-project:** Copy `spec-driven-dev/skills/*` into `<your-project>/.claude/skills/` instead.

### Cursor

Cursor natively supports Agent Skills (`SKILL.md`) in `~/.cursor/skills/` (global), `.cursor/skills/` (per-project), or `.agents/skills/` (per-project):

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
- **Per-project:** Copy `spec-driven-dev/skills/*` into `<your-project>/.cursor/skills/` (or `<your-project>/.agents/skills/`).

For **Codex** / other Agent Skills hosts and subagent capability notes, see the [Installation & Host Setup Guide](docs/harnesses.md).

### Upgrading from `v1.x`

`v2.0.0` standardized all 6 skills with the `sdd-` prefix (your existing `docs/` and `AGENTS.md` artifacts stay 100% compatible). Before copying `v2.0.0`, remove any old unprefixed skill folders (`spec-status`, `grill-my-idea`, `generate-prd`, `architecture-and-standards`, `implement-milestone`, `code-review`) from your host's skills/plugins directory—see [Upgrading from v1.x](docs/harnesses.md#upgrading-from-v1x) for copy-paste cleanup commands.

## Quickstart

Start from a greenfield idea—or run `/sdd-status` in an existing project to jump to the right gate.

1. **Clarify the problem & user journey**
   ```text
   /sdd-discover Help teams book shared lab equipment without spreadsheet conflicts.
   ```
   Pick an interview style (*With recommendations*, *Open-ended*, or *Hybrid*), answer one question at a time, and validate the summary to generate `docs/project-idea.md` (`Gate: READY_FOR_PRD`).

2. **Generate a strictly sourced PRD**
   ```text
   /sdd-prd
   ```
   Produces `docs/prd.md` with Key User Journeys, `US-#` / `AC-X.Y` criteria, tagged `FR-#` / `NFR-#` IDs, and thin-vertical-slice milestones (`M1..Mn`), validated with `validate_prd.py`.

3. **Choose architecture, approve System Design & lock standards**
   ```text
   /sdd-architecture
   ```
   Review 2–3 tradeoff-backed options across all 7 ADR categories, approve the visual Mermaid System Design (`docs/architecture/system-design.md`), and generate `docs/standards/*`, `<100`-line `AGENTS.md`, and 6-gate CI parity.

4. **Plan & build Milestone 1 with strict TDD**
   ```text
   /sdd-implement M1
   ```
   Creates a Zero-Decision `docs/milestones/m1-plan.md` with an explicit **Write Allowlist**, waits for approval, builds via `RED -> GREEN -> REFACTOR`, runs the **5-Step Fresh Verification Gate**, and outputs `docs/milestones/m1-verification.md` (`Gate Verdict: READY_FOR_CODE_REVIEW`).

5. **Review delivered changes against specs & standards**
   ```text
   /sdd-code-review
   ```
   Auto-resolves the milestone `Baseline` SHA and Write Allowlist, then runs a two-axis review (**Standards & Security** vs. **Spec & Architecture**) and outputs `APPROVED` or `CHANGES_REQUESTED`.

6. **Check status anytime**
   ```text
   /sdd-status
   ```
   Inspects all 4 stages read-only and tells you the exact next command or blocker.

## Choose a Skill

| Skill | Purpose | Output | Guide |
| :--- | :--- | :--- | :--- |
| [`/sdd-status`](skills/sdd-status/SKILL.md) *(utility)* | Read-only status inspector across all 4 stages/gates that recommends the next skill | Status report + next command | [Docs](docs/skills/sdd-status.md) |
| [`/sdd-discover`](skills/sdd-discover/SKILL.md) | PM/BA one-question-at-a-time discovery interview (3 styles, As-Is vs. To-Be Mermaid journey, validation gate) | `docs/project-idea.md` | [Docs](docs/skills/sdd-discover.md) |
| [`/sdd-prd`](skills/sdd-prd/SKILL.md) | Strictly sourced PRD with Key User Journeys (§5), testable `FR-#` / `NFR-#` IDs, `v2+` ID preservation, and explicit `Gaps` | `docs/prd.md` | [Docs](docs/skills/sdd-prd.md) |
| [`/sdd-architecture`](skills/sdd-architecture/SKILL.md) | 7-category ADR options, Mermaid System Design (`erDiagram`, contracts, flows), anti-fluff standards, `<100`-line `AGENTS.md`, and 6 CI gates | `docs/adr/`, `docs/architecture/system-design.md`, `docs/standards/`, `AGENTS.md`, CI | [Docs](docs/skills/sdd-architecture.md) |
| [`/sdd-implement`](skills/sdd-implement/SKILL.md) | Thin-vertical-slice Zero-Decision plan, Write Allowlist, strict TDD with `FR-#` linkage, and 5-Step Fresh Verification | Tested code + `m#-plan.md` + `m#-verification.md` | [Docs](docs/skills/sdd-implement.md) |
| [`/sdd-code-review`](skills/sdd-code-review/SKILL.md) *(review)* | Two-axis diff review (`Standards & Security` vs. `Spec & Architecture`) with auto-detected `Baseline` and Write Allowlist checks | Two-axis report (`APPROVED` / `CHANGES_REQUESTED`) | [Docs](docs/skills/sdd-code-review.md) |

## Iterating After Milestone Review

Once `/sdd-implement` finishes with `Gate Verdict: READY_FOR_CODE_REVIEW`, run [`/sdd-code-review`](skills/sdd-code-review/SKILL.md) (`git diff <baseline>..HEAD`) and validate the delivered slice with users or stakeholders, then choose the matching path without breaking requirement traceability:

- **In-scope fixes or polish:** Address review findings on the current milestone branch (updating `docs/milestones/m#-plan.md` and its Write Allowlist if new files are needed), then re-run the 5-Step Fresh Verification Gate and `validate_milestone.py verify`.
- **Next planned milestone (`M2+`, unchanged scope):** Run `/sdd-implement` for the next milestone in `docs/prd.md` §11. If `M2+` introduces new entities or endpoints, propose the `docs/architecture/system-design.md` extension during Step 1 for approval and include it in the Write Allowlist.
- **Evolving requirements (`docs/prd.md` → `v2`):** Re-run `/sdd-discover` or `/sdd-prd` to save `docs/prd-v2.md` (or update `docs/prd.md` with `Version: v2`). **Never reuse or renumber existing `FR-#` / `NFR-#` IDs**—mark retired IDs `[Deprecated]` or `[Superseded by FR-X]` and append new IDs sequentially so existing tests and prior `m#-verification.md` audit trails stay intact.
- **Evolving architecture (`ADR-NNNN` / System Design):** Run `/sdd-architecture` (or propose the update in Step 1) to append sequential `docs/adr/NNNN-title.md` files continuing from the highest existing `NNNN`, mark replaced ADRs `Status: Superseded by ADR-NNNN` without deleting or renumbering old ADRs, update `docs/architecture/system-design.md`, `docs/standards/*`, `AGENTS.md`, and CI config as needed, and run `validate_architecture.py` before running `/sdd-implement` on the next slice.

See [Workflow & Quality Gates](docs/workflow.md#iterating-after-milestone-review) for the full lifecycle guide.

## Learn More

- [Getting Started](docs/getting-started.md) — philosophy, prerequisites, and target repository artifact layout.
- [Workflow & Quality Gates](docs/workflow.md) — all 4 stages, validator commands, Goldfish reviews, and `v2` / `M2+` iteration rules.
- [Skills Reference](docs/skills.md) — directory of all 6 skills and when to use each.
- [Installation & Host Setup](docs/harnesses.md) — setup instructions and capability matrix for Antigravity, Claude Code, Cursor, and Codex.

## Contribute

Contributions are welcome! Read [CONTRIBUTING.md](CONTRIBUTING.md) for the repository layout, local validator checks, and PR guidelines, or open an issue on [GitHub Issues](https://github.com/sasi86/spec-driven-dev/issues).

## License

This project is licensed under the [MIT License](LICENSE).
