# Code Review Guide

Use this reference alongside `SKILL.md` to execute consistent, unbiased two-axis reviews across both subagent-capable and single-agent hosts.

## 1. Why Two Independent Axes

A milestone or branch change can pass one axis and fail the other:
- **Standards pass, Spec fail:** Idiomatic, clean code that misses an `FR-#` acceptance criterion, drops a non-happy-path state, or breaks an `ADR-NNNN` / `system-design.md` contract.
- **Spec pass, Standards fail:** Every `FR-#` works, but the code introduces duplicated logic, `SEC-NN` gaps, missing `FR-#` test linkage, or unapproved dependencies.

Keeping **Standards & Security** and **Spec & Architecture** separate—and never reranking across them—ensures neither axis hides defects in the other.

---

## 2. Severity & Verdict Rubric

| Severity | Meaning | Verdict Impact |
| :--- | :--- | :--- |
| **BLOCKER** | Security vulnerability (`SEC-NN`), data loss/corruption risk, missing required `FR-#` / `AC-X.Y` behavior, broken `ADR-NNNN` / `system-design.md` contract, unapproved dependency, or `m#-verification.md` `BLOCKED` | Forces `CHANGES_REQUESTED` |
| **MAJOR** | Clear violation of `docs/standards/*` / `AGENTS.md`, missing non-happy-path handling or `FR-#` test linkage, unapproved out-of-allowlist file edit, or structural design defect | Forces `CHANGES_REQUESTED` |
| **MINOR** | Localized code smell, minor readability/naming issue, or small test gap that does not violate a hard rule | `APPROVED` (fix optional / polish) |
| **SUGGESTION** | Non-blocking improvement idea for future slices | `APPROVED` (advisory only) |

---

## 3. Axis Checklists

### Axis 1: Standards, Security & Smells

1. **Project standards first:** Inspect `AGENTS.md`, `docs/standards/{coding,security,testing,git}.md`, and `CONTRIBUTING.md` (if present). Check:
   - `CODE-NN`: Error handling/taxonomy, strict typing, function boundaries, no dead code or silent catches.
   - `SEC-NN`: Input validation, authz/authn checks, no hardcoded secrets/tokens, safe queries/command execution, no unapproved packages in manifests/lockfiles.
   - `TEST-NN`: Tests exist for new/changed behavior and link to `FR-#` / `NFR-#` IDs; non-happy-path cases (`Empty`, `Error`, `Boundary`, `Unauthorized`) are covered rather than mocked away.
   - `GIT-NN`: Scope hygiene and commit conventions (do not flag formatting/lint rules already enforced automatically by CI).
2. **Smell baseline (judgement calls only):** Apply these heuristics to the diff when not overridden by repo standards:
   - **Mysterious Name:** Identifier fails to reveal intent → rename clearly.
   - **Duplicated Code:** Same logic shape repeated across hunks/files → extract shared helper.
   - **Feature Envy:** Function reaches heavily into another module/object's internals → move closer to the data.
   - **Data Clumps:** Same group of parameters/fields passed together repeatedly → group into a typed struct/object.
   - **Primitive Obsession:** Raw strings/numbers representing domain concepts needing validation → introduce a small domain type/helper.
   - **Repeated Switches:** Same `if/elif` or `switch` dispatch duplicated across sites → replace with a lookup map or polymorphism.
   - **Shotgun Surgery / Divergent Change:** One logical change scattered everywhere, or one module modified for unrelated reasons → align module boundaries.
   - **Speculative Generality:** Unused hooks, flags, or abstractions built for unrequested future needs → inline/delete until needed.
   - **Message Chains / Middle Man:** Deep `a.b().c().d()` reach-throughs or pass-through wrappers → simplify the interface.

*Override rule:* A documented standard in `docs/standards/*` or `AGENTS.md` always beats the smell baseline. Never raise formatting or lint nitpicks that CI already checks.

### Axis 2: Spec, ADR & Architecture Compliance

Read the active `docs/prd*.md`, `docs/adr/NNNN-*.md`, `docs/architecture/system-design.md`, and `docs/milestones/m#-plan.md` (and `m#-verification.md` if present):
1. **Completeness (`FR-#`, `NFR-#`, `AC-X.Y`):** Every in-scope requirement and acceptance criterion for the milestone is implemented end-to-end (no stubbed handlers or skipped non-happy-path states).
2. **Scope discipline & Write Allowlist:** Flag any unrequested behavior (scope creep) or out-of-allowlist files reported by `prepare_review.py`.
3. **Architecture & contract fidelity:** Changes respect chosen `ADR-NNNN` decisions, `system-design.md` schemas/endpoints/sequence flows, and approved dependency boundaries.
4. **Verification alignment:** `m#-verification.md` traceability matrix matches actual files/tests in the diff and reports `Gate Verdict: READY_FOR_CODE_REVIEW`.

---

## 4. Subagent & Sequential Pass Prompts

When the host supports parallel subagents, launch both read-only subagents together; otherwise run Pass 1 then Pass 2 sequentially in isolation.

### Axis 1 Prompt (Standards, Security & Smells)
```text
You are reviewing a code diff on Axis 1 (Standards, Security & Smells) ONLY. Do not evaluate product requirements or edit files.

Context:
- Diff command: git diff <baseline>..HEAD (plus any working-tree changes noted below)
- Commit list: <commits>
- Standards files to read: <list from prepare_review.py>

Smell baseline (judgement calls only; repo standards override; skip anything CI linters/formatters enforce):
Mysterious Name, Duplicated Code, Feature Envy, Data Clumps, Primitive Obsession, Repeated Switches, Shotgun Surgery, Divergent Change, Speculative Generality, Message Chains, Middle Man.

Return under 450 words:
1. Documented standard breaches (`CODE-NN` / `SEC-NN` / `TEST-NN` / `GIT-NN` / `AGENTS.md`), each with [BLOCKER|MAJOR|MINOR], file/line or hunk, and rule ID.
2. Any baseline smells observed, each marked [MINOR|SUGGESTION] with file/hunk and concrete fix.
If none, state "No Standards or Security findings."
```

### Axis 2 Prompt (Spec, ADR & Architecture)
```text
You are reviewing a code diff on Axis 2 (Spec, ADR & Architecture Compliance) ONLY. Do not critique code style or smells.

Context:
- Diff command: git diff <baseline>..HEAD
- Active milestone: <M# or "none">
- Out-of-allowlist files detected: <list or "none">
- Spec & architecture files to read: <PRD, ADRs, system-design.md, m#-plan.md, m#-verification.md from prepare_review.py>

Return under 450 words:
1. Missing or partial `FR-#` / `NFR-#` / `AC-X.Y` behaviors (quote the spec ID/line), marked [BLOCKER|MAJOR].
2. Unrequested scope creep or unexplained out-of-allowlist edits, marked [MAJOR|MINOR].
3. Contradictions with `ADR-NNNN` or `docs/architecture/system-design.md` contracts/schemas, marked [BLOCKER|MAJOR].
If none, state "No Spec or Architecture findings."
```
