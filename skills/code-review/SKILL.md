---
name: code-review
description: >-
  Review milestone or branch changes since a baseline commit along two independent
  axes: Standards & Security (docs/standards/*, AGENTS.md, and code-smell baseline)
  and Spec & Architecture (docs/prd*.md FR/NFR/AC, docs/adr/*, system-design.md,
  and m#-plan.md Write Allowlist). Auto-detects Baseline from docs/milestones/m#-plan.md,
  runs parallel subagents when supported (or sequential isolated passes), and emits
  an APPROVED or CHANGES_REQUESTED verdict. Use after /implement-milestone reaches
  READY_FOR_CODE_REVIEW, before merging a branch/PR, or when asked to review since X.
---

# Code Review

Perform a read-only, two-axis review of the changes since a pinned baseline commit without mutating repository files by default:

- **Axis 1 — Standards, Security & Smells:** Does the diff conform to `AGENTS.md`, `docs/standards/{coding,security,testing,git}.md`, and clean design heuristics?
- **Axis 2 — Spec, ADR & Architecture:** Does the diff faithfully implement the active `M#` / `FR-#` / `NFR-#` / `AC-X.Y` requirements, `ADR-NNNN` decisions, `docs/architecture/system-design.md` contracts, and Write Allowlist without scope creep?

Separating the two axes prevents clean code on the wrong spec—or spec-complete code that breaks project standards—from masking the other.

## Workflow

### 1. Gather review context (`prepare_review.py`)

Run the deterministic context inspector first:

```bash
python <skill-dir>/scripts/prepare_review.py --root .
```

*(Pass `--base <commit|branch|tag>` to override the baseline, `--milestone M#` to target a specific milestone, or `--json` for structured output.)*

- **Stop cleanly** if the baseline cannot be resolved (exit `1`) or the diff is empty (exit `2`), and report why.
- **Check verification gate:** Note `m#-verification.md` status (`READY_FOR_CODE_REVIEW` vs. `BLOCKED` / missing). If verification has not passed, warn prominently up front before reporting findings.

### 2. Load the review guide

Read `references/review-guide.md` for:
- The **Axis 1** smell baseline and override rules (repo standards always win; skip checks already enforced by CI linters/formatters/type-checkers).
- The **Axis 2** spec/ADR/allowlist traceability checklist.
- The severity taxonomy (`BLOCKER`, `MAJOR`, `MINOR`, `SUGGESTION`) and verdict criteria.

### 3. Inspect the diff across both axes

Capture the diff once (committed `git diff <baseline>..HEAD`, plus staged/unstaged working-tree diffs if present and relevant).

- **Hosts with isolated subagents (Antigravity, Claude Code, etc.):** Spawn two **parallel read-only subagents** using the prompts in `references/review-guide.md` §4 so Axis 1 and Axis 2 do not pollute each other's context. Paste the resolved file paths, diff command, commit list, and (for Axis 1) the smell baseline directly into each subagent prompt.
- **Single-agent hosts / no subagent support:** Execute Axis 1 and Axis 2 as two distinct, sequential passes using the exact same checklists and output budgets.

If no `docs/prd*.md`, `docs/adr/`, or `docs/milestones/m#-plan.md` exists, skip Axis 2 spec checks and state `"No spec artifacts found in repo"` under Axis 2 (or review against a spec path if the user supplied one).

### 4. Report side by side (`APPROVED` vs. `CHANGES_REQUESTED`)

Present the final report using `assets/review-report-template.md` under separate `## Standards & Security` and `## Spec & Architecture` headings.

- **Do not merge or rerank findings across axes.** Keep each axis's findings independent.
- **Determine verdict:**
  - `CHANGES_REQUESTED` if either axis has any `BLOCKER` or `MAJOR` finding (or if `Gate Verdict` in `m#-verification.md` is `BLOCKED`).
  - `APPROVED` if both axes have zero `BLOCKER`/`MAJOR` findings (even if `MINOR` or `SUGGESTION` notes remain).
- **Recommend the exact next action:**
  - On `CHANGES_REQUESTED`: point back to `/implement-milestone M#` (fix in-scope defects, update `m#-plan.md` Write Allowlist if new files are needed, and re-run the 5-Step Fresh Verification Gate + `validate_milestone.py verify`).
  - On `APPROVED`: recommend advancing to the next planned milestone (`/implement-milestone M#+1`) or evolving requirements (`/grill-my-idea` / `/generate-prd` for `v2`).

## Rules

- **Read-only by default:** Never edit application code, tests, or milestone files during `/code-review`. Only write `docs/milestones/m#-review.md` if the user explicitly asks to persist the review report.
- **Cite exact evidence:** Every finding must cite a concrete file/hunk and the violated rule (`CODE-NN`, `SEC-NN`, `TEST-NN`, `ADR-NNNN`, `FR-#`, `AC-X.Y`, or named smell).
- **No fabricated checks:** Only cite files, diffs, rules, and verification outputs directly observed in tool output.
