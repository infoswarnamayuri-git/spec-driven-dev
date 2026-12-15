# /spec-status

Inspect your repository's spec-driven artifacts across all four gated stages and recommend the exact next command or unblock action—without editing any files.

## Start here

Start with `/spec-status` whenever you return to a project, onboard onto an existing repo, or want to know which gate comes next. You do not need to remember which validator script or stage file to check first.

`/spec-status` runs a deterministic, read-only inspection over your repository:

1. **Stage 1 — Idea (`docs/project-idea*.md`):** Checks whether the latest project idea file exists, passes all 11 structural checks, and has `Open questions: None` (`READY_FOR_PRD` vs. `BLOCKED_BY_OPEN_QUESTIONS`).
2. **Stage 2 — PRD (`docs/prd*.md`):** Checks whether the latest PRD passes all 12 structural and ID checks, detects defined milestones (`M1..Mn`), and inspects `## 12. Gaps` (`READY_FOR_ARCHITECTURE` vs. `HAS_OPEN_GAPS`).
3. **Stage 3 — Architecture & System Design:** Validates `AGENTS.md` (`< 100` lines), `docs/adr/NNNN-*.md`, `docs/architecture/system-design.md`, `docs/standards/{testing,coding,security,git}.md`, and the 6 required CI quality gates.
4. **Stage 4 — Milestones (`docs/milestones/m#-plan.md` & `m#-verification.md`):** Checks each detected milestone's plan validity, `Status` (`Draft` / `Approved` / `In Progress` / `Completed`), `Baseline` SHA, verification report validity, and `Gate Verdict` (`READY_FOR_CODE_REVIEW` vs. `BLOCKED`).

`/spec-status` strictly honors every gate: it never skips a blocked or invalid stage, never edits files, and never resolves open questions or gaps on its own.

## What you get

A concise terminal summary (or `--json` payload) showing each stage's status, any validation errors, and the single recommended next command (`/grill-my-idea`, `/generate-prd`, `/architecture-and-standards`, `/implement-milestone M#`, or an external/host `/code-review <baseline>` review once all milestones pass).

```text
Spec-Driven Status (/path/to/your-project)
------------------------------------------------------------
1. Idea         : VALID | Gate: READY_FOR_PRD | File: docs/project-idea.md
2. PRD          : VALID | Gate: READY_FOR_ARCHITECTURE | File: docs/prd.md | Milestones: M1, M2
3. Architecture : VALID | CI: .github/workflows/ci.yml
4. Milestones   :
   - M1: plan=Completed | verdict=READY_FOR_CODE_REVIEW | baseline=abc1234
   - M2: plan=NO_PLAN | verdict=NONE | baseline=-
------------------------------------------------------------
Next recommended: /implement-milestone M2
Why             : M2 has no milestone plan yet. (M1 passed verification — run /code-review abc1234 if not yet reviewed.)
```

## Examples

Run via slash command in your coding assistant:

```text
/spec-status
```

Or run the inspector script directly from your terminal (replacing `<plugin-dir>` with your installed `spec-driven-dev` path):

```bash
python <plugin-dir>/skills/spec-status/scripts/spec_status.py --root .
```

Pass `--ci-path` if your CI configuration lives outside standard locations (such as `.github/workflows/*.yml`, `.gitlab-ci.yml`, `.circleci/config.yml`), or `--json` for machine-readable output:

```bash
python <plugin-dir>/skills/spec-status/scripts/spec_status.py --root . --ci-path build/ci.yml --json
```

## Full instructions

Read the [`spec-status` skill instructions](../../skills/spec-status/SKILL.md) and [`spec_status.py`](../../skills/spec-status/scripts/spec_status.py) in the repository.
