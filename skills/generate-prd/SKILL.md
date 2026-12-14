---
name: generate-prd
description: >-
  Generate a structured, testable Product Requirements Document (docs/prd.md) strictly from docs/project-idea.md (or a user-specified idea file). Use after a grill-me interview is complete and open questions are resolved, or whenever the user asks to write a PRD, create product requirements, draft docs/prd.md, or turn an idea doc into formal requirements without inventing unstated details.
---

# Generate PRD

Turn an agreed project idea document into a rigorous, strictly sourced Product Requirements Document (`docs/prd.md`).

## Before starting

1. **Locate the source file:** Read `docs/project-idea.md` and nothing else as a source of requirements. Reading only the agreed idea file prevents unconfirmed brainstorm notes, existing code, or assumptions from leaking into the PRD.
   - If `docs/project-idea.md` does not exist (and the user did not specify another path), stop and ask the user which file to use and where it is located.
2. **Check "Open questions":** Inspect the `Open questions` section in the source file.
   - If any unresolved questions remain (such as bullet points, unchecked `- [ ]` items, or `TBD` entries), stop, list them for the user, and do **not** write the PRD.
   - Treat an empty section, `None`, `N/A`, or fully checked-off (`- [x]`) items with recorded answers as resolved.
3. **Check for an existing PRD:** If `docs/prd.md` already exists, ask the user before overwriting it, and offer the alternative of saving to a new versioned filename (e.g., `docs/prd-v2.md`, or the next available `vN`).

## Rules

- **Strictly sourced:** Use only facts stated in the source idea file.
- **Never invent:** Do not fabricate requirements, success metrics, user roles, SLAs, or constraints. If a PRD section asks for something the source file did not specify, record what is missing under `12. Gaps` instead of guessing.
- **Testable requirements:** Write every requirement so an engineer or QA can objectively verify pass/fail—avoid vague terms like "fast", "easy", or "robust" unless the source file gives a concrete criterion.
- **Stable IDs:** Number all functional and non-functional requirements (`FR-1`, `FR-2`, ... and `NFR-1`, `NFR-2`, ...) so downstream test cases, specs, and implementation tasks can reference them unambiguously.
  - *Example:* `FR-1: Users can export a recording as WAV; export completes with a valid audio file header.`
  - *Example:* `NFR-1 (Performance): Audio playback starts within 500 ms of clicking Play on a local 1-hour file.`

## Output: `docs/prd.md`

Write the PRD (to `docs/prd.md`, or the approved versioned path) with these exact 12 sections in order:

1. **Overview and problem statement**
2. **Goals and success metrics**
3. **Non-goals**
4. **Users and roles**
5. **User stories with acceptance criteria**
6. **Functional requirements (`FR-#`)**
7. **Non-functional requirements (`NFR-#`)** — performance, availability, security, compliance, scalability
8. **Integrations and data** — what data is handled and how sensitive it is
9. **Assumptions and constraints**
10. **Risks and dependencies**
11. **Milestones** — thin vertical slices delivering end-to-end user value, not horizontal technical layers
12. **Gaps** — anything the idea file didn't answer (e.g., missing NFR targets, unspecified compliance rules, or undefined roles)

If a section has no source material at all, state `None specified in source — see Gaps.` and log the missing detail under `12. Gaps`.

## After writing

- Summarize the items in **Gaps** and ask the user to resolve them.
- Do not start architecture, technical design, task breakdown, or code.
