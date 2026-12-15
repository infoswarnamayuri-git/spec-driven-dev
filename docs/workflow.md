# Workflow & Quality Gates

Every stage in `spec-driven-dev` is separated by an explicit **human approval pause** and a **deterministic Python validator**. You do not have to guess whether an artifact is ready for the next stage—the validators check structure, placeholders, IDs, traceability, and gate readiness automatically.

> **Note on CLI paths:** Inside your AI assistant session, skills resolve `<skill-dir>` automatically. When running validators manually from a target project directory, replace `<plugin-dir>` with your local `spec-driven-dev` clone or installed skills folder (for example `~/.gemini/config/plugins/spec-driven-dev`).

## The Four Stages

### Stage 1: Discovery Interview (`/grill-my-idea`)

- **Purpose:** Act as a PM/BA before any architecture or code is discussed. Challenge vague claims (*"fast"*, *"for everyone"*, *"standard security"*), map the **As-Is** vs. **To-Be** process (including a Mermaid **To-Be User Journey** for multi-step or multi-role flows), and surface unresolved questions.
- **Human Gate:** Choose your interview style (*With recommendations*, *Open-ended*, or *Hybrid*) up front; validate the structured summary before `docs/project-idea.md` is written.
- **Validator Gate:**
  ```bash
  python <plugin-dir>/skills/grill-my-idea/scripts/validate_project_idea.py docs/project-idea.md
  ```
  Reports `READY_FOR_PRD` only when all 11 sections exist in order, zero template placeholders remain, and `## 11. Open questions` is `None`. Otherwise reports `BLOCKED_BY_OPEN_QUESTIONS`.

### Stage 2: Strictly Sourced PRD (`/generate-prd`)

- **Purpose:** Convert `docs/project-idea.md` (and *nothing else* as a source of requirements) into a behavioral-altitude `docs/prd.md`. Includes **Key User Journeys** in §5, `Given / When / Then` acceptance criteria (`AC-X.Y`), tagged functional requirements (`FR-# [Must|Should|Could] [M#] [US-#]`), measurable `NFR-#`s, data/integration tables, thin-vertical-slice milestones (`M1..Mn`), and a Non-Happy-Path State Check (*Empty, Error, Offline, Unauthorized, Boundary*).
- **Human Gate:** Review the Source Reconciliation summary and approve before `docs/prd.md` is written. Optionally spawn a **Goldfish** zero-context subagent to read *only* `docs/prd.md` and flag ambiguities or missing non-happy-path states.
- **Validator Gate:**
  ```bash
  python <plugin-dir>/skills/generate-prd/scripts/validate_prd.py docs/prd.md
  ```
  Verifies all 12 sections, zero placeholders, unique sequential `FR-#`/`NFR-#` IDs, traceability tags, and `## 12. Gaps` status (`READY_FOR_ARCHITECTURE` vs. `HAS_OPEN_GAPS`).

### Stage 3: Architecture, System Design & Standards (`/architecture-and-standards`)

Executed in three strict steps:

1. **Step 1 — Decisions:** Inspects brownfield repo manifests/tooling (if any), surfaces any PRD `§12 Gaps` affecting architecture, and presents **2–3 tradeoff-backed options** mapped to `NFR-#`/`FR-#` across all **7 mandatory categories** (*Tech stack & runtime*, *Data & storage*, *Auth & security*, *Integrations*, *Observability & error handling*, *Testing & quality tooling*, *Git workflow & CI/CD platform*). **Stops** for your choice on every ADR.
2. **Step 2 — System Design (`docs/architecture/system-design.md`):** Translates the approved PRD and ADRs into a visual blueprint with a Mermaid high-level architecture diagram, Mermaid `erDiagram` + lifecycle table, API/interface contracts, Mermaid `sequenceDiagram` + failure handling, and a concrete `M1` / `M2+` Milestone Scope Map. **Stops** for your explicit approval before writing final files.
3. **Step 3 — Write:** Generates sequential `docs/adr/NNNN-title.md` files, anti-fluff `docs/standards/{testing,coding,security,git}.md` (each rule formatted with `### [PREFIX-NN]`, concrete `Rule:`, `Traces: ADR-NNNN | NFR-#`, and `Enforced by:`, plus mandatory `FR-#` test linkage and no-unapproved-dependencies rules), a `< 100`-line `AGENTS.md`, and CI config covering all **6 gates** (*test*, *coverage*, *lint*, *type-check*, *dependency-scan*, *SAST*) with 1:1 command parity to `AGENTS.md`.
- **Validator Gate:**
  ```bash
  python <plugin-dir>/skills/architecture-and-standards/scripts/validate_architecture.py --root .
  ```
  Pass `--ci-path <path>` if your CI config is in a non-standard location.

### Stage 4: Thin-Slice Implementation (`/implement-milestone`)

Delivers one Milestone (`M#`) at a time through three steps:

1. **Step 1 — Slice Plan & Approval Gate:** Records the git `Baseline` SHA, creates/switches to the milestone branch, runs a **Contradiction Audit** across PRD, ADRs, System Design, Standards, and `AGENTS.md`, authors a Zero-Decision `docs/milestones/m#-plan.md` with an explicit **Write Allowlist** (`Create` / `Modify` / `Delete`) and Happy + Non-Happy-Path tests per task (`T1..Tn`), validates with:
   ```bash
   python <plugin-dir>/skills/implement-milestone/scripts/validate_milestone.py plan docs/milestones/m#-plan.md --prd docs/prd.md --milestone M#
   ```
   Optionally runs a **Goldfish Readiness Review** subagent, then **stops** for your approval.
2. **Step 2 — Execute (Strict TDD + Standards):** Follows `RED -> GREEN -> REFACTOR` with `FR-#` linkage in tests, runs `AGENTS.md` checks per task, updates checkboxes, and **halts on drift** if implementation requires touching a file outside the Write Allowlist, adding an unapproved dependency, or changing PRD/ADR/System Design contracts.
3. **Step 3 — 5-Step Fresh Verification Gate & Report:** Runs every required `AGENTS.md` and `docs/standards/security.md` check **fresh on the final code**, verifies `Manual/Device` items (`PASS` or `PENDING_MANUAL`), writes `docs/milestones/m#-verification.md` with a complete Requirement Traceability Matrix and `Gate Verdict: READY_FOR_CODE_REVIEW`, and validates boundaries with:
   ```bash
   python <plugin-dir>/skills/implement-milestone/scripts/validate_milestone.py verify docs/milestones/m#-plan.md --report docs/milestones/m#-verification.md --root . --base <baseline>
   ```
   *(Pass `--strict-allowlist` to treat any file outside the Write Allowlist as a hard error.)*

## Optional Goldfish Reviews (Fresh Subagents)

Borrowing from the Elephant-Goldfish Model, Stages 2 and 4 support optional **Goldfish** reviews on hosts that can spawn isolated subagents:

- **Stage 2 (`generate-prd`):** A fresh subagent reads *only* `docs/prd.md` (no `docs/project-idea.md` or chat history) to catch untestable wording, hidden assumptions, missing non-happy-path states, or broken `US-#` / `FR-#` / `M#` links.
- **Stage 4 (`implement-milestone`):** A fresh subagent reads *only* `docs/milestones/m#-plan.md` and the governing specs to catch ambiguities, hidden decisions, or Write Allowlist gaps before any code is written.

If your AI host does not support isolated subagents, the deterministic validators and human gates still run in full.

## Iterating After Milestone Review

Once `/implement-milestone` finishes with `Gate Verdict: READY_FOR_CODE_REVIEW` and you run your host's code-review step (such as an optional external `/code-review <baseline>` skill or manual `git diff <baseline>..HEAD` review) and validate the delivered slice with stakeholders, choose the matching path without breaking requirement or audit traceability:

1. **In-scope fixes or polish:** Address review or QA findings on the current milestone branch (updating `docs/milestones/m#-plan.md` and its Write Allowlist if new files are needed), then re-run the 5-Step Fresh Verification Gate and `validate_milestone.py verify`.
2. **Next planned milestone (`M2+`, unchanged PRD):** Run `/implement-milestone` for the next milestone in `docs/prd.md` §11. If `M2+` adds new entities, tables, or endpoints, propose the `docs/architecture/system-design.md` extension during Step 1 for approval and include `docs/architecture/system-design.md` in the Write Allowlist.
3. **Evolving requirements (`docs/prd.md` → `v2`):** When product validation changes scope or adds features, re-run `/grill-my-idea` or `/generate-prd` to produce `docs/prd-v2.md` (or update `docs/prd.md` with `Version: v2`). **Never reuse or renumber shipped `FR-#` / `NFR-#` IDs**—mark retired IDs `[Deprecated]` or `[Superseded by FR-X]` and append new IDs sequentially (`FR-N+1`, ...) so existing tests and prior `m#-verification.md` audit trails stay intact. When planning against `docs/prd-v2.md`, pass `--prd docs/prd-v2.md` to `validate_milestone.py plan`.
4. **Evolving architecture (`ADR-NNNN` / System Design):** When new scope or review feedback requires a new dependency, contract, or stack change, run `/architecture-and-standards` (or propose updates in Step 1) to append sequential `docs/adr/NNNN-title.md` files continuing from the highest existing `NNNN`, mark replaced ADRs `Status: Superseded by ADR-NNNN` without deleting or renumbering old ADRs, update `docs/architecture/system-design.md`, `docs/standards/*`, `AGENTS.md`, and CI config as needed, and re-run `validate_architecture.py` before starting the next milestone.
