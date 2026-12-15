---
name: generate-prd
description: >-
  Generate a structured, testable Product Requirements Document (docs/prd.md) strictly from docs/project-idea.md (or a user-specified idea file). Use after a grill-me interview is complete and open questions are resolved, or whenever the user asks to write a PRD, create product requirements, draft docs/prd.md, or turn an idea doc into formal requirements without inventing unstated details.
---

# Generate PRD

Turn an agreed project idea document into a rigorous, strictly sourced, traceable Product Requirements Document (`docs/prd.md`).

## Before starting

1. **Locate the source file:** Read `docs/project-idea.md` and nothing else as a source of requirements. Reading only the agreed idea file prevents unconfirmed brainstorm notes, existing code, or assumptions from leaking into the PRD.
   - If `docs/project-idea.md` does not exist (and the user did not specify another path), stop and ask the user which file to use and where it is located.
2. **Check "Open questions":** Inspect the `Open questions` section in the source file.
   - If any unresolved questions remain (such as bullet points, unchecked `- [ ]` items, or `TBD` entries), stop, list them for the user, and do **not** write the PRD.
   - Treat an empty section, `None`, `N/A`, or fully checked-off (`- [x]`) items with recorded answers as resolved.
3. **Check for an existing PRD:** If `docs/prd.md` already exists, ask the user before overwriting it, and offer the alternative of saving to a new versioned filename (e.g., `docs/prd-v2.md`, or the next available `vN`). When evolving an existing PRD to `v2+`, read the prior PRD solely to keep shipped `FR-#` / `NFR-#` IDs intact (never as a substitute for the approved source idea file).
4. **Load authoring guide:** Read `references/prd-guide.md` for fluff vs. testable examples, anti-weeds altitude rules, `US-#`/`FR-#`/`NFR-#`/`M#` traceability rules, and the non-happy-path state checklist.

## Rules

- **Strictly sourced:** Use only facts stated in the source idea file.
- **Never invent:** Do not fabricate requirements, success metrics, user roles, SLAs, or constraints. If a PRD section asks for something the source file did not specify, record what is missing under `12. Gaps` instead of guessing.
- **Anti-weeds altitude:** Stay at the product/behavioral level (*what* and *why*). Do not prescribe database schemas, frameworks, or internal APIs unless explicitly mandated in `docs/project-idea.md`.
- **Testable requirements:** Write every `FR-#`, `NFR-#`, and `Given / When / Then` Acceptance Criterion so an engineer or QA can objectively verify pass/fail—avoid vague terms like "fast", "easy", or "robust" unless the source file gives a concrete criterion.
- **Traceable, stable IDs:**
  - Number functional and non-functional requirements sequentially (`FR-1`, `FR-2`, ... and `NFR-1`, `NFR-2`, ...). When evolving a PRD (`v2+`), never reuse or renumber shipped IDs—mark retired IDs `[Deprecated]` or `[Superseded by FR-X]` and append new IDs sequentially (`references/prd-guide.md` §3.6).
  - Tag each `FR-#` with priority, milestone, and user story (`[Must|Should|Could] [M#] [US-#]`), and link each `AC-X.Y` to the `FR-#` it verifies.
  - Check core flows against the **Non-Happy-Path State Checklist** (`references/prd-guide.md` §4: Empty, Error, Offline, Unauthorized, Boundary) and log any unspecified behaviors in `12. Gaps`.

## Pre-Write Gate (Source Reconciliation & Approval)

Before writing `docs/prd.md`:

1. **Source Reconciliation Check:** Cross-check all 11 sections of `docs/project-idea.md` to confirm every requirement, metric, role, integration, constraint, and risk is mapped to a PRD section or explicitly logged in `12. Gaps`—with nothing silently dropped or invented.
2. **Pre-Write Summary & Approval Gate:** Present the concise summary (`references/prd-guide.md` §5) covering Source Reconciliation, Goals/Metrics, Roles/Stories/`FR-#`/`NFR-#` counts, `M1..Mn` thin vertical slices, and `12. Gaps`, and ask the user to approve before writing the file.

## Output: `docs/prd.md`

Once approved, read `assets/prd-template.md` and write `docs/prd.md` (or the approved versioned path) preserving its metadata header (`Status`, `Date`, `Source`, `Version`) and exact 12 numbered `##` sections in order:

1. **Overview and problem statement**
2. **Goals and success metrics** (Primary + Guardrail Metrics tables)
3. **Non-goals**
4. **Users and roles**
5. **User stories with acceptance criteria** (Key User Journeys flow for multi-step workflows + `US-#` stories with `Given / When / Then` ACs linked to `FR-#`)
6. **Functional requirements (`FR-#`)** (tagged `[Must|Should|Could] [M#] [US-#]`)
7. **Non-functional requirements (`NFR-#`)** — performance, availability, security, compliance, scalability
8. **Integrations and data** (Integrations table + Data classification, storage/encryption, and retention/deletion lifecycle table)
9. **Assumptions and constraints**
10. **Risks and dependencies** (Risk-Impact-Mitigation table)
11. **Milestones** — thin vertical slices delivering end-to-end user value, not horizontal technical layers
12. **Gaps** — `None` when resolved, or list anything the idea file didn't answer

If a section has no source material at all, state `None specified in source — see Gaps.` and log the missing detail under `12. Gaps`.

## After writing

1. **Validate the output:** Run `python <skill-dir>/scripts/validate_prd.py <output-path>` to verify all 12 sections are present in order, zero template placeholders remain, `FR-#` / `NFR-#` IDs are unique and sequential, and the `12. Gaps` gate status (`READY_FOR_ARCHITECTURE` vs. `HAS_OPEN_GAPS`) is reported accurately. Resolve any errors before handing off.
2. **Optional Goldfish Comprehension Review (subagent-only):** If the user requests a comprehension review (or for complex PRDs), spawn a subagent with **zero prior context** that reads **only** `docs/prd.md` (not `docs/project-idea.md` or conversation history) to flag ambiguities, untestable phrasing, missing non-happy-path states, or broken `US-#` / `FR-#` / `M#` references.
3. Summarize the items in `12. Gaps` (if any) and ask the user to resolve them or confirm readiness for `/architecture-and-standards`.
4. Do not start architecture, technical design, task breakdown, or code.
