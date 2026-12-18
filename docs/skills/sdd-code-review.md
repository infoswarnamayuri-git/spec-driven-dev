# /sdd-code-review

Run a read-only, two-axis review of your milestone or branch diff against `spec-driven-dev` standards, security rules, requirements (`FR-#` / `NFR-#`), ADRs, System Design contracts, and Write Allowlist boundaries.

## What it does

`/sdd-code-review` reviews `git diff <baseline>..HEAD` (and any uncommitted changes if present) across **two independent axes** so clean code on the wrong spec—or spec-complete code that violates project standards—never masks the other:

1. **Axis 1 — Standards, Security & Smells:**
   - Audits against `AGENTS.md`, `docs/standards/{coding,security,testing,git}.md`, and `CONTRIBUTING.md` (including `FR-#` test linkage and no unapproved dependencies), skipping rules already enforced by CI linters/formatters.
   - Applies a pragmatic code-smell baseline (duplication, feature envy, data clumps, primitive obsession, repeated switches, speculative generality, message chains) as labelled judgement calls where repo standards always win.
2. **Axis 2 — Spec, ADR & Architecture Compliance:**
   - Audits against the active `docs/prd*.md` (`FR-#`, `NFR-#`, `AC-X.Y`), chosen `docs/adr/NNNN-*.md`, `docs/architecture/system-design.md` contracts/ERD, and `docs/milestones/m#-plan.md` tasks + Write Allowlist.
   - Flags missing/partial behaviors, unrequested scope creep, contract drift, or out-of-allowlist edits.

On hosts that support isolated subagents (Antigravity, Claude Code), both axes run in **parallel read-only subagents**; on single-agent hosts, they run as two isolated sequential passes.

### Deterministic context preparation

Before reviewing, `/sdd-code-review` runs:

```bash
python <plugin-dir>/skills/sdd-code-review/scripts/prepare_review.py --root .
```

- Auto-detects `Baseline` from the latest `docs/milestones/m#-plan.md` (or accepts `--base <commit|branch|tag>` and `--milestone M#`).
- Checks `docs/milestones/m#-verification.md` for `Gate Verdict: READY_FOR_CODE_REVIEW` (warning prominently if missing or `BLOCKED`).
- Lists committed + working-tree changed files and flags any edits outside the plan's **Write Allowlist**.
- Inventories all governing `docs/standards/*`, `docs/adr/*`, `docs/prd*.md`, and `docs/architecture/system-design.md` paths.

## When to use it

- Immediately after `/sdd-implement` finishes Step 3 with `Gate Verdict: READY_FOR_CODE_REVIEW`.
- Before merging a feature/milestone branch or PR.
- Anytime you want a two-axis diff review since a specific commit, branch, or tag (`/sdd-code-review <ref>`).

## What you get

- Separate `## Standards & Security` and `## Spec & Architecture` reports (never merged or reranked across axes)
- Severity-tagged findings (`BLOCKER`, `MAJOR`, `MINOR`, `SUGGESTION`) with rule/requirement citations
- A clear **`Review Verdict: APPROVED`** or **`CHANGES_REQUESTED`** and exact next command (`/sdd-implement M#` for fixes, or advancing to `M#+1` / `v2`)

## Examples

Auto-detect the active milestone baseline from `docs/milestones/m#-plan.md`:

```text
/sdd-code-review
```

Review against an explicit commit SHA or branch:

```text
/sdd-code-review main
```

```text
/sdd-code-review abc1234
```

Run the context helper directly from your terminal:

```bash
python <plugin-dir>/skills/sdd-code-review/scripts/prepare_review.py --root . --json
```

## Full instructions

Read the [`sdd-code-review` skill instructions](../../skills/sdd-code-review/SKILL.md), [Code Review Guide](../../skills/sdd-code-review/references/review-guide.md), [Review Report Template](../../skills/sdd-code-review/assets/review-report-template.md), and [`prepare_review.py`](../../skills/sdd-code-review/scripts/prepare_review.py) in the repository.
