# AGENTS.md

<!-- Keep this file strictly under 100 lines. Do not duplicate docs/prd.md, docs/adr/*, or docs/standards/*. -->

## Commands

> Exact 1:1 parity with CI gates. For greenfield repos, these commands take effect once Milestone 1 scaffolds the project manifest and tooling.

- **Run:** `[command to start app locally]`
- **Test:** `[command to run full test suite]`
- **Changed-code coverage:** `[command to measure coverage on changed code]`
- **Lint:** `[command to run linter/formatter check]`
- **Type-check:** `[command to run static type checker]`

## Repository structure

- `src/` — Application source code
- `tests/` — Automated tests (mapped to `FR-#` IDs)
- `docs/prd.md` — Approved Product Requirements Document
- `docs/adr/` — Architecture Decision Records (`ADR-NNNN`)
- `docs/architecture/system-design.md` — Approved system architecture, data model (ERD), and API/interface contracts
- `docs/standards/` — Engineering standards (`testing.md`, `coding.md`, `security.md`, `git.md`)

## Hard rules

- Implement one Milestone at a time from `docs/prd.md`; never pull in future milestones.
- Write tests first referencing `FR-#` IDs (`docs/standards/testing.md`).
- Run all Commands above locally and confirm they pass before reporting completion.
- Never silently resolve PRD gaps or ADR conflicts—stop and ask the user.
- Never introduce new third-party dependencies or change API/schema contracts without user/ADR approval.
- Follow all rules in `docs/standards/coding.md`, `docs/standards/security.md`, and `docs/standards/git.md`.

## Governing documents

- [PRD](docs/prd.md)
- [Architecture Decision Records](docs/adr/)
- [System Design](docs/architecture/system-design.md)
- [Testing Standards](docs/standards/testing.md)
- [Coding Standards](docs/standards/coding.md)
- [Security Standards](docs/standards/security.md)
- [Git Standards](docs/standards/git.md)
