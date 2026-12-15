---
name: architecture-and-standards
description: >-
  Turn an approved PRD (docs/prd.md) into Architecture Decision Records (ADRs), engineering standards, AGENTS.md, and CI quality gates. Use after the PRD is approved, or whenever the user asks to design architecture from docs/prd.md, create ADRs, define coding/testing/security/git standards, generate AGENTS.md, or set up CI enforcement.
---

# Architecture and Standards

Translate an approved PRD into explicit architecture decisions, traceable anti-fluff engineering standards, a lean `AGENTS.md`, and automated CI gates—without making unilateral technical choices.

## Before starting

1. **Locate the PRD:** Read `docs/prd.md` (or the user-specified PRD path) as the authoritative source of requirements. Do not treat unapproved brainstorms or notes as requirements.
   - If `docs/prd.md` does not exist (and the user did not specify another path such as `docs/prd-v2.md`), stop and ask the user for the PRD file and location.
2. **Inspect brownfield repo tooling (if any):** You may inspect existing repository manifests (`package.json`, `pyproject.toml`, `go.mod`, `Cargo.toml`), linter/formatter configs, and existing CI files to detect already-fixed tooling and constraints—without treating unapproved docs as requirements.
3. **Check for unresolved PRD Gaps:** If `12. Gaps` in the PRD contains unresolved items that affect architecture choices, surface them in Step 1 rather than silently assuming answers. Record each resolved `12. Gaps` answer in the corresponding `ADR-NNNN` under `## References`.

## Step 1: Decisions

Read `references/standards-and-adr-guide.md` (§3–§4) for the stack-mapping quick-reference table and ADR guidance.

1. Identify all architecture decisions required by the PRD across all **7 categories** so every standard has a governing ADR:
   - **Tech stack & runtime** (language, framework, package manager, runtime version)
   - **Data & storage** (database, migrations, caching, file/object storage, retention)
   - **Auth & security** (authentication, authorization, secrets management, validation, dependency/SAST tooling)
   - **Integrations** (external APIs, webhooks, queues/events, retry/idempotency)
   - **Observability & error handling** (structured logging, metrics/tracing, error taxonomy, health checks)
   - **Testing & quality tooling** (test runner, changed-code coverage tool & threshold, linter, formatter, type-checker)
   - **Git workflow & CI/CD platform** (branching model, commit convention, PR/review policy, CI/CD platform & gates)
   *(If a category is already fixed by brownfield manifests/CI, confirm keeping it with the user and record an ADR for it.)*
2. For each decision, present **2–3 options** with tradeoffs mapped explicitly to `NFR-#` (and relevant `FR-#`) IDs, plus your **recommendation** and why. Include any unresolved `12. Gaps` items that need the user's answer.
3. **STOP.** Wait for the user's choice on every decision. Never decide alone.

## Step 2: Write

Before writing, check if `AGENTS.md`, `docs/standards/*`, or CI config already exist; if so, ask before overwriting (or offer to update/version cleanly). If `docs/adr/` already exists, continue sequential numbering from the highest existing `NNNN`.

Read `references/standards-and-adr-guide.md` and use the templates in `assets/`:

1. **ADRs (`docs/adr/NNNN-title.md`):** Use `assets/adr-template.md` — one file per decision (`0001-...`, `0002-...`, sequential without gaps), including `Status`, `References` (`FR-#` / `NFR-#` and any resolved `12. Gaps`), `Context`, `Decision`, `Alternatives considered`, and `Consequences`.
2. **Engineering standards:** Use `assets/standards-template.md` and `references/standards-and-adr-guide.md` (§1–§2) to write:
   - `docs/standards/testing.md` (must require `FR-#` linkage in tests)
   - `docs/standards/coding.md`
   - `docs/standards/security.md`
   - `docs/standards/git.md`
   Every rule must use the mandatory anti-fluff format (`### [PREFIX-NN]` heading, concrete pass/fail `Rule:`, `Traces: ADR-NNNN | NFR-#`, and `Enforced by:`).
3. **`AGENTS.md` (strictly `< 100` lines):** Use `assets/agents-template.md`.
   - Enforce **1:1 command parity** between `AGENTS.md` (**Run**, **Test**, **Changed-code coverage**, **Lint**, **Type-check**) and the CI configuration.
   - For **greenfield repos** where manifests/tooling don't exist yet, keep the Milestone 1 scaffolding note in `AGENTS.md` stating that these commands take effect once Milestone 1 scaffolds the project manifest and tooling.
   - Link to `docs/prd.md`, `docs/adr/`, and `docs/standards/*` without duplicating their contents.
4. **CI configuration:** Create or update the CI pipeline for the chosen platform (e.g., `.github/workflows/ci.yml`, `.gitlab-ci.yml`, `.circleci/config.yml`) enforcing all 6 gates with 1:1 command parity to `AGENTS.md`:
   - Tests
   - Coverage on changed code
   - Lint
   - Type-checking
   - Dependency scanning
   - SAST scanning

## After writing

1. **Validate the output:** Run `python <skill-dir>/scripts/validate_architecture.py` (pass `--ci-path <path>` if using a non-standard CI file location) and resolve any reported errors before handing off.
2. Summarize the created ADRs, standards files, `AGENTS.md`, CI gates, and validator result, and confirm readiness to move on to `/implement-milestone`.

## Rules

- **Traceability:** Every rule in `docs/standards/*` must trace back to at least one `ADR-NNNN` or `NFR-#` ID.
- **Test linkage:** `docs/standards/testing.md` and test plans must require referencing `FR-#` IDs.
- **No fluff:** Reject vague rules ("clean code", "fast", "appropriate security"); every rule must have an objective pass/fail criterion and an enforcement mechanism.
- **Surface conflicts:** If an ADR or user choice conflicts with the PRD, flag the conflict explicitly and ask how to resolve it—never resolve silently.
- **Scope boundary:** Stop after writing and validating the architecture, standards, `AGENTS.md`, and CI config; do not start writing application feature code unless asked.
