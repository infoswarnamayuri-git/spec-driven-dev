---
name: architecture-and-standards
description: >-
  Turn an approved PRD (docs/prd.md) into Architecture Decision Records (ADRs), engineering standards, AGENTS.md, and CI quality gates. Use after the PRD is approved, or whenever the user asks to design architecture from docs/prd.md, create ADRs, define coding/testing/security/git standards, generate AGENTS.md, or set up CI enforcement.
---

# Architecture and Standards

Translate an approved PRD into explicit architecture decisions, traceable engineering standards, a lean `AGENTS.md`, and automated CI gates—without making unilateral technical choices.

## Before starting

1. **Locate the PRD:** Read `docs/prd.md` and nothing else as the source of requirements (so unapproved brainstorms or guesses don't override the PRD).
   - If `docs/prd.md` does not exist (and the user did not specify another path such as `docs/prd-v2.md`), stop and ask the user for the PRD file and location.
2. **Check for unresolved PRD Gaps:** If `12. Gaps` in the PRD contains unresolved items that affect architecture choices, surface them in Step 1 rather than silently assuming answers.

## Step 1: Decisions

1. Identify all architecture decisions required by the PRD (including tech stack, data/storage, auth/security, integrations, testing strategy, and CI platform if not already fixed).
2. For each decision, present **2–3 options** with tradeoffs mapped explicitly to `NFR-#` (and relevant `FR-#`) IDs, plus your **recommendation** and why.
3. **STOP.** Wait for the user's choice on every decision. Never decide alone.

## Step 2: Write

Before writing, check if `AGENTS.md`, `docs/standards/*`, or CI config already exist; if so, ask before overwriting (or offer to update/version cleanly). If `docs/adr/` already exists, continue numbering from the highest existing `NNNN`.

After the user confirms all decisions, create:

1. **ADRs (`docs/adr/NNNN-title.md`)** — one file per decision containing:
   - `Status` (e.g., `Accepted`)
   - `References` (`FR-#` / `NFR-#` IDs)
   - `Context`
   - `Decision`
   - `Alternatives considered`
   - `Consequences`
2. **Engineering standards:**
   - `docs/standards/testing.md`
   - `docs/standards/coding.md`
   - `docs/standards/security.md`
   - `docs/standards/git.md`
3. **`AGENTS.md` (strictly under 100 lines):**
   - Run, test, and lint commands
   - Repository structure
   - Hard rules
   - Links to `docs/prd.md`, `docs/adr/`, and `docs/standards/` (do not duplicate their contents)
4. **CI configuration:**
   - Enforce tests, coverage on changed code, lint, type-checking, dependency scanning, and SAST scanning, matching the chosen stack and CI platform.

## Rules

- **Traceability:** Every rule in `docs/standards/*` must trace back to an `ADR-NNNN` or `NFR-#` ID.
- **Test linkage:** Test standards and test plans must require referencing `FR-#` IDs.
- **Surface conflicts:** If an ADR or user choice conflicts with the PRD, flag the conflict explicitly and ask how to resolve it—never resolve silently.
- **Scope boundary:** Stop after writing the architecture, standards, `AGENTS.md`, and CI config; do not start writing application feature code unless asked.
