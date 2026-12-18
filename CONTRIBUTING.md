# Contributing to Spec-Driven Development

Thanks for contributing to `spec-driven-dev`! This repository packages an open-source [Agent Skills](https://agentskills.io) plugin with deterministic Python validators and templates for Antigravity, Claude Code, Cursor, and compatible hosts.

## Repository Layout

```text
spec-driven-dev/
├── assets/                     # Plugin branding assets (logo.svg)
├── docs/                       # User-facing documentation & skill guides
│   ├── getting-started.md
│   ├── workflow.md
│   ├── harnesses.md
│   ├── skills.md
│   └── skills/                 # Individual skill reference pages
├── skills/                     # Installable Agent Skills
│   ├── grill-my-idea/          # Stage 1: PM/BA interview + validate_project_idea.py
│   ├── generate-prd/           # Stage 2: Traceable PRD + validate_prd.py
│   ├── architecture-and-standards/  # Stage 3: ADRs, System Design, Standards, CI + validate_architecture.py
│   ├── implement-milestone/    # Stage 4: Thin-slice TDD + validate_milestone.py
│   ├── code-review/            # Review: Two-axis diff review + prepare_review.py
│   └── spec-status/            # Utility: Read-only pipeline inspector + spec_status.py
├── LICENSE
├── plugin.json
└── README.md
```

Each skill directory follows the same layout:
- `SKILL.md` — concise, actionable instructions loaded by the AI assistant
- `references/` — detailed authoring, interview, or implementation guides
- `assets/` — strict Markdown templates for generated artifacts
- `scripts/` — deterministic Python 3.10+ gate validators (standard library only)

## Local Checks Before Opening a PR

All validator scripts intentionally use **only the Python standard library** so projects do not need extra dependencies to enforce gates.

Run syntax compilation and CLI checks across all scripts before submitting changes:

```bash
python -m py_compile \
  skills/spec-status/scripts/spec_status.py \
  skills/grill-my-idea/scripts/validate_project_idea.py \
  skills/generate-prd/scripts/validate_prd.py \
  skills/architecture-and-standards/scripts/validate_architecture.py \
  skills/implement-milestone/scripts/validate_milestone.py \
  skills/code-review/scripts/prepare_review.py
```

Verify each CLI entrypoint runs cleanly:

```bash
python skills/spec-status/scripts/spec_status.py --root .
python skills/grill-my-idea/scripts/validate_project_idea.py --help
python skills/generate-prd/scripts/validate_prd.py --help
python skills/architecture-and-standards/scripts/validate_architecture.py --help
python skills/implement-milestone/scripts/validate_milestone.py --help
python skills/code-review/scripts/prepare_review.py --help
```

If you modify a template (`skills/*/assets/*.md`) or a validator (`skills/*/scripts/*.py`), test the validator against both:
1. Valid artifacts (including backward-compatible `v1`/legacy artifacts where supported), and
2. Invalid artifacts (missing sections, unreplaced placeholders, unresolved gates/gaps, or allowlist violations).

## Design Principles for Contributions

- **Preserve human gates:** Never remove user sign-off pauses between discovery, PRD authoring, architecture/system design decisions, and milestone execution.
- **Keep `SKILL.md` focused:** Put lengthy examples, rubrics, and checklists into `references/` so `SKILL.md` stays crisp and easy for agents to follow.
- **Keep validators dependency-free:** Scripts under `skills/*/scripts/` must run on stock Python 3.10+ without third-party `pip` packages.
- **Preserve backward compatibility:** Existing projects may use `v1` PRDs without `[M#]` tags or `v2+` evolved specs—avoid breaking existing document conventions without a documented migration path.
- **Keep docs in sync:** If you add a flag, template section, or gate status to a skill or validator, update the matching page in `docs/skills/` and `README.md`.

## Submitting Changes

1. Fork the repository and create a topic branch (`feat/...`, `fix/...`, or `docs/...`).
2. Keep pull requests focused on a single skill, validator fix, or documentation improvement.
3. Describe what changed, why, and what local checks you ran in your PR description.

## Reporting Issues

Open an issue on [GitHub Issues](https://github.com/sasi86/spec-driven-dev/issues) with:
- The host agent you are using (Antigravity, Claude Code, Cursor, etc.)
- The skill or validator script involved
- Steps to reproduce and any validator output
