# /generate-prd

Turn a validated `docs/project-idea.md` into a rigorous, strictly sourced, traceable Product Requirements Document (`docs/prd.md`).

## What it does

`generate-prd` treats `docs/project-idea.md` (or a user-specified idea file) as the **sole** source of requirements so unconfirmed notes or assumptions never leak into the spec:

1. **Enforces the Stage 1 Gate:** Inspects `## 11. Open questions` in the idea file. If unresolved items remain, it stops, lists them, and refuses to write the PRD.
2. **Stays at behavioral altitude (anti-weeds):** Specifies *what* the system must do and *why*—never prescribing database schemas, frameworks, or internal routes unless explicitly mandated in `docs/project-idea.md`.
3. **Never invents details:** Anything missing from the idea file is logged under `## 12. Gaps` instead of guessed.
4. **Builds end-to-end traceability:**
   - **Key User Journeys (§5):** Opens §5 with a Mermaid or numbered user journey linking `US-#` stories for multi-step/multi-role products.
   - **User Stories & Acceptance Criteria (`US-#` / `AC-X.Y`):** Uses `Given / When / Then` criteria citing the `FR-#` each verifies.
   - **Functional Requirements (`FR-#`):** Numbered sequentially and tagged `[Must|Should|Could] [M#] [US-#]`.
   - **Non-Functional Requirements (`NFR-#`):** Categorized and objectively measurable.
   - **Non-Happy-Path Checklist:** Checks core flows against *Empty, Error, Offline/Degraded, Unauthorized, and Boundary* states.
   - **Thin-Vertical-Slice Milestones (`M1..Mn`):** Each milestone delivers end-to-end user value (never horizontal layers).
5. **Pre-Write Source Reconciliation Gate:** Presents a reconciliation summary across all 11 sections of `docs/project-idea.md` and waits for your approval before writing `docs/prd.md`.
6. **Preserves `v2+` IDs:** When evolving an existing PRD (`docs/prd-v2.md` or `Version: v2`), never reuses or renumbers shipped `FR-#`/`NFR-#` IDs—retired IDs are marked `[Deprecated]` or `[Superseded by FR-X]` and new requirements append sequentially.

## When to use it

- Immediately after `/grill-my-idea` reports `READY_FOR_PRD`.
- When evolving product requirements to `v2+` after milestone validation.

## What you get

A 12-section `docs/prd.md` using the [PRD template](../../skills/generate-prd/assets/prd-template.md), validated by:

```bash
python <plugin-dir>/skills/generate-prd/scripts/validate_prd.py docs/prd.md
```

- **`READY_FOR_ARCHITECTURE`:** All 12 sections exist in order, zero placeholders remain, `FR-#`/`NFR-#` IDs are unique and sequential, and `## 12. Gaps` is `None`. Ready for [`/architecture-and-standards`](architecture-and-standards.md).
- **`HAS_OPEN_GAPS`:** Unspecified details are listed in `## 12. Gaps` for resolution.

Optionally, on hosts supporting isolated subagents, you can request a **Goldfish Comprehension Review**—a zero-context subagent reads *only* `docs/prd.md` to catch ambiguities, untestable phrasing, or broken traceability references.

## Examples

```text
/generate-prd
```

```text
/generate-prd Use docs/project-idea-v2.md to produce docs/prd-v2.md without renumbering shipped v1 FR IDs.
```

## Full instructions

Read the [`generate-prd` skill instructions](../../skills/generate-prd/SKILL.md), [PRD Authoring Guide](../../skills/generate-prd/references/prd-guide.md), and [`validate_prd.py`](../../skills/generate-prd/scripts/validate_prd.py) in the repository.
