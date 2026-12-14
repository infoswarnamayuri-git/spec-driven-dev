# Project Idea: `spec-driven-dev` Optimization

## 1. Overview & problem statement

The current [`grill-my-idea`](../skills/grill-my-idea/SKILL.md) skill in `spec-driven-dev` jumps straight into a 10-topic checklist and attaches a recommended answer to every question. This creates three gaps:

1. **Missing process context:** It does not explicitly map the user's current ("as-is") process or how the proposed application improves it ("to-be").
2. **Weak challenge & validation:** It lacks an explicit Product Manager / Business Analyst (PM/BA) discovery mindset that challenges assumptions, uncovers missing requirements, and validates understanding with the user before writing `docs/project-idea.md`.
3. **Unpredictable output & style:** Without supporting resources (`assets/`, `references/`, `scripts/` where appropriate) and objective third-person phrasing, agent outputs can vary in structure and quality.

This optimization enhances `grill-my-idea` (and aligns the remaining 3 skills in `spec-driven-dev` where needed) to deliver structured, predictable, PM/BA-grade discovery and requirement traceability while keeping `SKILL.md` files lean and token-efficient.

## 2. Users and roles

- **Solo builders / developers:** Use `spec-driven-dev` to turn a rough idea into a validated spec and tested code without skipping requirement discovery.
- **Product owners / BAs:** Use `grill-my-idea` to articulate business problems, target users, and process improvements in plain language before any technical design begins.
- **AI coding agents:** Consume `SKILL.md` and its supporting resources (`references/`, `assets/`, `scripts/`) to run a consistent, predictable workflow.

## 3. Current process & proposed improvement

- **Current process (As-Is):**
  - `grill-my-idea` immediately walks through 10 checklist topics, always proposing a recommended answer.
  - Users can passively accept defaults without explaining their actual business workflow or pain points.
  - `docs/project-idea.md` is written directly without a pre-write validation summary gate.
  - Supporting templates, reference guides, and validation scripts are absent from the skill folder.
- **Proposed improvement (To-Be):**
  - **PM/BA discovery persona:** Guide discovery one question at a time, understanding the business problem, target users, current process vs. improvement, missing requirements, and potential problems—without jumping into coding or architecture.
  - **Hybrid questioning:** Ask open-ended questions first for business problem, users, and As-Is/To-Be process; offer recommended answers/options when narrowing scope, trade-offs, and non-functional requirements.
  - **Pre-write validation gate:** Summarize the complete understanding and ask the user to validate it before writing `docs/project-idea.md`.
  - **Supporting resources:** Include appropriate `assets/` (e.g., `docs/project-idea.md` template), `references/` (e.g., PM/BA questioning & challenge patterns), and `scripts/` (where appropriate for deterministic validation/checks) to keep `SKILL.md` concise and make agent output predictable.
  - **Third-person objective style:** Write skill descriptions and instructions in an objective, third-person perspective describing capabilities rather than first-person commands.
  - **Cross-skill alignment:** Refactor or align `generate-prd`, `architecture-and-standards`, and `implement-milestone` where needed to preserve end-to-end traceability (including the new As-Is/To-Be process section).

## 4. Scope

- Enhance `skills/grill-my-idea/SKILL.md` with PM/BA discovery rules, hybrid questioning, pre-write validation gate, and third-person objective phrasing.
- Add supporting resources (`references/`, `assets/`, and `scripts/` where appropriate) for predictable agent output.
- Update the `docs/project-idea.md` output structure to include **Current process & proposed improvement**.
- Align `generate-prd`, `architecture-and-standards`, and `implement-milestone` (and `README.md` if applicable) so downstream stages consume the enhanced `docs/project-idea.md` cleanly and follow consistent third-person conventions.

## 5. Non-goals

- Jumping into application code or technical architecture during the `grill-my-idea` discovery phase.
- Automatically modifying the user's global installed plugin directory (`%USERPROFILE%\.gemini\config\plugins\spec-driven-dev\`) unless explicitly requested.

## 6. Scale & performance

- Not a runtime web service; "performance" means **token efficiency and low context bloat** for AI agents.
- Keep `SKILL.md` files concise by placing detailed templates, checklists, and examples in `assets/` and `references/` loaded on demand.

## 7. Integrations and data sensitivity

- **Integrations:** Antigravity skill/plugin loader (`plugin.json`, `SKILL.md` frontmatter, and standard skill folders `references/`, `scripts/`, `assets/`).
- **Data sensitivity:** No external APIs, credentials, or PII; all artifacts are local Markdown/script files in the repository.

## 8. Compliance

- None (internal developer/agent workflow plugin).

## 9. Success metrics

- Every `grill-my-idea` session produces a user-validated `docs/project-idea.md` containing clear As-Is vs. To-Be process mapping, challenged assumptions, and zero unvalidated assumptions.
- `SKILL.md` files remain concise and written in objective third-person style, with supporting `assets/`, `references/`, and/or `scripts/` yielding consistent, predictable outputs across runs.
- Strict requirement traceability is preserved across all 4 stages (`project-idea.md` -> `prd.md` -> `ADRs/standards` -> `tested code`).

## 10. Assumptions, risks, and constraints

- **Constraint:** Skill descriptions and documentation must use objective, third-person phrasing.
- **Constraint:** Supporting scripts (if added) must be cross-platform or clearly documented for Windows PowerShell and POSIX environments.
- **Risk:** Overloading `references/` or `scripts/` with unnecessary complexity could slow agents down; each supporting resource must earn its place by directly improving output predictability.

## 11. Open questions

None
