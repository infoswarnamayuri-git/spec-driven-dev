# /architecture-and-standards

Translate an approved PRD (`docs/prd.md`) into explicit Architecture Decision Records, a visual System Design blueprint, anti-fluff engineering standards, a lean `AGENTS.md`, and automated CI gates—without making unilateral technical choices.

## What it does

Executed in three gated steps:

### Step 1: Decisions (User Chooses Every ADR)
- Reads the active PRD and inspects any existing brownfield manifests (`package.json`, `pyproject.toml`, `go.mod`, `Cargo.toml`), linter configs, or CI files.
- Surfaces any unresolved PRD `§12 Gaps` affecting architecture.
- Presents **2–3 concrete options** with tradeoffs mapped to `NFR-#` / `FR-#` across all **7 mandatory categories**:
  1. Tech stack & runtime
  2. Data & storage
  3. Auth & security
  4. Integrations
  5. Observability & error handling
  6. Testing & quality tooling
  7. Git workflow & CI/CD platform
- **Stops** and waits for your explicit choice on every decision.

### Step 2: System Design (`docs/architecture/system-design.md`)
- Drafts a visual and contractual blueprint from the approved PRD and your Step 1 choices:
  - **High-Level Architecture:** Mermaid component/deployment `flowchart` + component responsibilities traced to `ADR-NNNN`, `FR-#`, and `NFR-#`.
  - **Data Model & Storage:** Mermaid `erDiagram` + entities, PK/FK, indexes, and retention/audit rules (or `N/A — stateless`).
  - **API & Interface Contracts:** Endpoints, CLI commands, or module boundaries with authz, validation, response shapes, and error codes.
  - **Key Flows & Failure Handling:** Mermaid `sequenceDiagram` + timeouts, retries, idempotency, and fallbacks.
  - **Milestone Scope Map:** Concrete `M1` boundary and `M2+` outline.
- **Stops** and waits for your approval before writing files.

### Step 3: Write & Validate
- **`docs/adr/NNNN-title.md`:** Sequential ADRs starting at `0001`. When evolving architecture (`v2+`), continues numbering from `max + 1` and marks replaced ADRs `Status: Superseded by ADR-NNNN` without deleting or renumbering old ADRs.
- **`docs/architecture/system-design.md`:** Approved System Design blueprint.
- **`docs/standards/{testing,coding,security,git}.md`:** Every rule uses the mandatory anti-fluff format (`### [PREFIX-NN]`, concrete `Rule:`, `Traces: ADR-NNNN | NFR-#`, `Enforced by:`), including mandatory `FR-#` linkage in `testing.md` and explicit user/ADR approval before adding new third-party dependencies in `security.md` / `AGENTS.md`.
- **`AGENTS.md` (strictly `< 100` lines):** Lean working contract with **1:1 command parity** to CI (**Run**, **Test**, **Changed-code coverage**, **Lint**, **Type-check**) and links to all governing docs.
- **CI configuration:** Enforces all **6 gates** (*test*, *coverage*, *lint*, *type-check*, *dependency-scan*, *SAST*).

## When to use it

- After `docs/prd.md` is approved (or `READY_FOR_ARCHITECTURE`).
- When evolving stack decisions, dependencies, contracts, or CI gates after a milestone review.

## What you get

Validated architecture artifacts checked by:

```bash
python <plugin-dir>/skills/architecture-and-standards/scripts/validate_architecture.py --root .
```

Pass `--ci-path <path>` if your CI configuration uses a custom path.

## Examples

```text
/architecture-and-standards
```

```text
/architecture-and-standards Supersede ADR-0002 to adopt Redis caching for v2 and update system-design.md.
```

## Full instructions

Read the [`architecture-and-standards` skill instructions](../../skills/architecture-and-standards/SKILL.md), [Standards and ADR Authoring Guide](../../skills/architecture-and-standards/references/standards-and-adr-guide.md), and [`validate_architecture.py`](../../skills/architecture-and-standards/scripts/validate_architecture.py) in the repository.
