# /grill-my-idea

Sharpen a rough project idea, brainstorm, or notes into a complete, user-validated `docs/project-idea.md` through a focused, one-question-at-a-time PM/BA discovery interview.

## What it does

The assistant acts as an experienced Product Manager and Business Analyst. Before any code, database, or architecture discussion happens, it:

1. Absorbs any existing notes or brainstorm files (such as `brainstorm.md`) so you are never asked questions you already answered.
2. Checks whether `docs/project-idea.md` already exists and asks before overwriting (offering versioned filenames like `docs/project-idea-v2.md`).
3. Asks which **interview style** you prefer:
   - **With recommendations:** Proposes a concrete recommended answer (with rationale) on each question so you can confirm, tweak, or reject quickly.
   - **Open-ended:** Asks open-ended PM/BA questions without pre-filled answers.
   - **Hybrid:** Open-ended for problem, users, and as-is/to-be process; concrete recommendations for scope, trade-offs, and NFRs.
4. Interviews you **one question at a time** across 11 core areas, politely challenging vague claims (*"fast"*, *"for everyone"*, *"standard security"*) until they become concrete and testable.
5. Maps the **As-Is** vs. **To-Be** process—including a Mermaid **To-Be User Journey** flow in §3 for multi-step or multi-role workflows.
6. Presents a structured **Pre-Write Validation Summary** for your approval before creating `docs/project-idea.md`.

Unresolved items are never guessed or silently filled in; they are tracked explicitly under `## 11. Open questions`.

## When to use it

- At the start of a greenfield project or new major feature (`v2+`).
- When turning messy meeting notes or a `brainstorm.md` into an agreed scope.
- When `/spec-status` reports `MISSING` or `BLOCKED_BY_OPEN_QUESTIONS` for Stage 1.

## What you get

A validated `docs/project-idea.md` following the 11-section [project-idea template](../../skills/grill-my-idea/assets/project-idea-template.md), checked automatically by:

```bash
python <plugin-dir>/skills/grill-my-idea/scripts/validate_project_idea.py docs/project-idea.md
```

- **`READY_FOR_PRD`:** All 11 sections are present in order, zero placeholders remain, and `## 11. Open questions` is `None`. Ready for [`/generate-prd`](generate-prd.md).
- **`BLOCKED_BY_OPEN_QUESTIONS`:** Unresolved questions remain; resolve them before generating a PRD.

## Examples

```text
/grill-my-idea
I want to build a lightweight booking tool so students can reserve shared study rooms without WhatsApp chaos.
```

```text
/grill-my-idea Turn brainstorm.md into docs/project-idea.md using the Hybrid style.
```

## Full instructions

Read the [`grill-my-idea` skill instructions](../../skills/grill-my-idea/SKILL.md), [PM/BA Interview Guide](../../skills/grill-my-idea/references/interview-guide.md), and [`validate_project_idea.py`](../../skills/grill-my-idea/scripts/validate_project_idea.py) in the repository.
