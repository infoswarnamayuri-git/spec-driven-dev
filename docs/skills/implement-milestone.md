# /implement-milestone

Plan, execute, and verify one thin-vertical-slice Milestone (`M#`) from `docs/prd.md` (or `docs/prd-vN.md`) using Zero-Decision planning, strict TDD, Write Allowlist boundaries, and fresh verification evidence.

## What it does

`implement-milestone` enforces the **Two Iron Laws**—strict `RED -> GREEN -> REFACTOR` TDD (with `Manual/Device:` exceptions only where automated tests cannot run) and **Fresh Verification Evidence** on the final diff—across three steps:

### Step 1: Slice Plan & Approval Gate
1. **Baseline & Branch:** Captures the git commit SHA (`git rev-parse HEAD`, `INITIAL_COMMIT`, or `NO_GIT`) as `Baseline` and creates/switches to the milestone branch per `docs/standards/git.md`.
2. **Contradiction Audit:** Cross-checks the active PRD (including `§12 Gaps`), `docs/adr/*.md`, `docs/architecture/system-design.md`, `docs/standards/*`, and `AGENTS.md`. Halts immediately if any conflict exists.
3. **Zero-Decision `docs/milestones/m#-plan.md`:** Defines exact `FR-#`/`NFR-#`/`ADR-NNNN` scope, an explicit **Write Allowlist** (`Create` / `Modify` / `Delete`), and dependency-ordered tasks (`T1..Tn`) with exact file paths, `Traces to`, and **Happy path** + **Non-happy path** tests (or `Manual/Device:` steps). For `M2+` milestones that introduce new entities or endpoints, proposes the `docs/architecture/system-design.md` extension for approval and adds it to the Write Allowlist.
4. **Plan Validator & Optional Goldfish Review:**
   ```bash
   python <plugin-dir>/skills/implement-milestone/scripts/validate_milestone.py plan docs/milestones/m#-plan.md --prd docs/prd.md --milestone M#
   ```
   *(Pass `--prd docs/prd-v2.md` for versioned PRDs; legacy PRDs without `[M#]` tags emit a backward-compatible warning instead of blocking.)* Optionally spawns a zero-context **Goldfish Readiness Review** subagent, then **stops** for your approval.

### Step 2: Execute (Strict TDD + Standards)
- Marks `Status: In Progress` and implements `T1..Tn` sequentially via `RED -> GREEN -> REFACTOR`, linking every test to its `FR-#` / `NFR-#` ID per `docs/standards/testing.md`.
- Runs affected-scope checks after each task and checks off `- [x] **T# — ...**`.
- **Halt on Drift:** Stops immediately if implementation requires touching a file outside the Write Allowlist, introducing an unapproved third-party dependency, or altering PRD/ADR/System Design contracts.

### Step 3: 5-Step Fresh Verification Gate & Report
- Executes every required command from `AGENTS.md` and `docs/standards/security.md` **fresh on the final code**.
- Writes `docs/milestones/m#-verification.md` with the **Requirement Traceability Matrix**, **Scope & File Boundary Check**, **Fresh Verification Evidence**, and `Gate Verdict: READY_FOR_CODE_REVIEW` (or `BLOCKED`).
- Updates `Status: Completed` in `docs/milestones/m#-plan.md` and runs:
  ```bash
  python <plugin-dir>/skills/implement-milestone/scripts/validate_milestone.py verify docs/milestones/m#-plan.md --report docs/milestones/m#-verification.md --root . --base <baseline>
  ```
  *(Add `--strict-allowlist` to treat any out-of-allowlist file as a hard error.)*
- Hands off with a recommendation to run an external/host code review against `<baseline>` (such as `/code-review <baseline>` or `git diff <baseline>..HEAD`).

## When to use it

- After `/architecture-and-standards` passes validation and you are ready to build `M1` (or `M2+`).
- When resuming an existing `docs/milestones/m#-plan.md` or iterating after code review.

## What you get

- Tested, standards-compliant vertical-slice implementation
- Audited `docs/milestones/m#-plan.md` and `docs/milestones/m#-verification.md`

## Examples

```text
/implement-milestone M1
```

```text
/implement-milestone M2 using docs/prd-v2.md
```

## Full instructions

Read the [`implement-milestone` skill instructions](../../skills/implement-milestone/SKILL.md), [Milestone Implementation Guide](../../skills/implement-milestone/references/implementation-guide.md), and [`validate_milestone.py`](../../skills/implement-milestone/scripts/validate_milestone.py) in the repository.
