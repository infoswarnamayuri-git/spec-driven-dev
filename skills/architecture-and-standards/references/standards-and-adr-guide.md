# Standards and ADR Authoring Guide

Reference guide for producing concrete, traceable ADRs, engineering standards (`docs/standards/*`), `AGENTS.md`, and CI gates.

---

## 1. Mandatory Anti-Fluff Rule Format

Every rule in `docs/standards/*.md` MUST be objectively verifiable and follow this exact structure:

```markdown
### [PREFIX-NN] Short Rule Title

- **Rule:** Concrete pass/fail criterion with exact thresholds, tools, or patterns.
- **Traces:** ADR-NNNN | NFR-#
- **Enforced by:** CI <job> | pre-commit | /code-review
```

### Fluff vs. Anti-Fluff Examples

| Bad (Fluff — rejected) | Good (Anti-fluff — concrete pass/fail) |
| --- | --- |
| "Write clean, well-tested code." | `### [TEST-01] Changed-code coverage minimum` — **Rule:** Line coverage on diff-changed lines must be `>= 80%` via `pytest --cov --cov-report=xml` + `diff-cover`. **Traces:** `ADR-0006`, `NFR-4`. **Enforced by:** `CI test-and-coverage`. |
| "Handle errors properly." | `### [CODE-02] No swallowed exceptions` — **Rule:** Empty `catch`/`except` blocks are forbidden; every caught error must either rethrow with context or log a structured error event with `error_code` and `request_id`. **Traces:** `ADR-0005`. **Enforced by:** `CI lint`, `/code-review`. |
| "Keep dependencies secure." | `### [SEC-03] Dependency vulnerability gate` — **Rule:** `npm audit --audit-level=high` must exit 0 with zero High/Critical CVEs before merge. **Traces:** `ADR-0003`, `NFR-2`. **Enforced by:** `CI dependency-scan`. |
| "Use good commit messages." | `### [GIT-01] Conventional Commits` — **Rule:** Every commit subject must match `^(feat|fix|chore|docs|refactor|test|ci)(\([a-z0-9-]+\))?: .{1,72}$`. **Traces:** `ADR-0007`. **Enforced by:** `pre-commit`, `CI commit-lint`. |

---

## 2. Concrete Scope for Each Standards File

### `docs/standards/testing.md` (`TEST-NN`)
- **Test pyramid & boundaries:** Define unit, integration, and E2E scope, where each lives (`tests/unit`, `tests/integration`, `tests/e2e`), and what may/may not be mocked.
- **Mandatory `FR-#` linkage:** Require every test file or test case to reference the `FR-#` ID(s) it verifies (e.g., in test name, describe block, or docstring/tag). Required by `/implement-milestone` and `validate_architecture.py`.
- **Changed-code coverage:** Exact tool, command (matching `AGENTS.md` and CI), and minimum percentage threshold on changed lines.
- **Determinism & fixtures:** No reliance on wall-clock time, random seeds without fixing, or live external networks in unit/integration tests.

### `docs/standards/coding.md` (`CODE-NN`)
- **Language & compiler/type-checker strictness:** Exact runtime version and strict flags (e.g., TypeScript `"strict": true`, Python `mypy --strict`, Go `go vet ./...`).
- **Formatting & linting:** Exact formatter/linter and zero-warning policy.
- **Error handling & observability:** Structured logging format, required context fields (e.g., `request_id`, `user_id`), and error taxonomy/propagation rules.
- **Module boundaries & API contracts:** Layering rules, input/output typing, and public function documentation requirements.

### `docs/standards/security.md` (`SEC-NN`)
- **Input validation & injection prevention:** Schema validation at all trust boundaries; parameterized queries only (zero string-interpolated SQL/shell commands).
- **AuthN / AuthZ:** Default-deny authorization checks on every protected route/handler; token/session lifetime and storage rules.
- **Secrets management:** Zero hardcoded secrets; environment/secret-manager injection only; secret scanning in pre-commit/CI.
- **Dependency approval & SAST gates:** Require explicit user or ADR approval before introducing new third-party dependencies (`SEC-NN` / `AGENTS.md`); define exact dependency-scan and SAST tools, severity thresholds (e.g., fail on High/Critical), and CVE exception/waiver process.

### `docs/standards/git.md` (`GIT-NN`)
- **Branching model:** Branch naming pattern (e.g., `feat/FR-12-short-slug`, `fix/...`) and protected main branch rules.
- **Commit format:** Commit message standard (e.g., Conventional Commits) and optional `FR-#` / `ADR-NNNN` references.
- **PR & review policy:** Required CI checks, `/code-review` pass before merge, max PR scope (one Milestone or slice task).
- **Merge strategy & hooks:** Squash/rebase/merge policy and local pre-commit checks.

---

## 3. Stack-Mapping Quick-Reference Table

Use this table to keep `AGENTS.md`, `docs/standards/*`, and CI configuration aligned with 1:1 command parity.

| Stack | Test Runner | Changed-Code Coverage | Linter / Formatter | Type-Checker | Dependency Scan | SAST Scan |
| --- | --- | --- | --- | --- | --- | --- |
| **TypeScript / Node.js** | `vitest run` or `jest` | `vitest --coverage` + `diff-cover` or Codecov/lcov diff | `eslint .` + `prettier --check .` (or `biome check .`) | `tsc --noEmit` | `npm audit --audit-level=high` / `pnpm audit` | `semgrep --config auto` or GitHub `codeql` |
| **Python** | `pytest` | `pytest --cov=src --cov-report=xml` + `diff-cover coverage.xml --fail-under=80` | `ruff check .` + `ruff format --check .` | `mypy --strict src` or `pyright` | `pip-audit` | `bandit -r src` + `semgrep --config auto` |
| **Go** | `go test ./...` | `go test -coverprofile=coverage.out ./...` + `diff-cover` | `golangci-lint run` | `go vet ./...` (compiler + vet) | `govulncheck ./...` | `gosec ./...` or `semgrep --config auto` |
| **Rust** | `cargo test` | `cargo tarpaulin --out Xml` + `diff-cover` | `cargo clippy -- -D warnings` + `cargo fmt --check` | `cargo check` (compiler) | `cargo audit` | `semgrep --config auto` |
| **Java / JVM** | `./gradlew test` or `mvn test` | JaCoCo XML + `diff-cover` | Checkstyle / Spotless | `javac` (compiler) + ErrorProne/NullAway | OWASP Dependency-Check / Trivy | `semgrep --config auto` or SpotBugs + FindSecBugs |

---

## 4. ADR & Decision Guidance

### The 7 Mandatory Decision Categories
Cover all 7 categories in Step 1 so every standard has a governing ADR:
1. **Tech stack & runtime** — Language, framework, package manager, runtime version.
2. **Data & storage** — Primary database, schema migrations, caching, file/object storage, retention.
3. **Auth & security** — AuthN/AuthZ mechanism, secrets management, validation, dependency/SAST tools.
4. **Integrations** — External APIs, webhooks, queues/events, retry/idempotency policy.
5. **Observability & error handling** — Structured logging, metrics/tracing, error taxonomy, health checks.
6. **Testing & quality tooling** — Test runner, changed-code coverage tool & threshold, linter, formatter, type-checker.
7. **Git workflow & CI/CD platform** — Branching, commit convention, PR/review policy, CI platform & gates.

### Brownfield Inspection & PRD Gaps
- **Brownfield repos:** Inspect existing manifests (`package.json`, `pyproject.toml`, `go.mod`, `Cargo.toml`), linter configs, and CI files to detect already-fixed tooling. Never treat unapproved docs (such as brainstorms or notes) as requirements. Confirm detected tooling with the user and record it in an ADR.
- **PRD `12. Gaps`:** Surface any unresolved gap affecting architecture in Step 1. Once the user answers, record the resolution in the corresponding `ADR-NNNN` under `## References` (`Resolved PRD Gaps: PRD §12 Gap: <question> -> <decision>`).
- **Numbering:** Number ADRs sequentially starting at `0001` (`0001-tech-stack.md`, `0002-data-storage.md`, ...). If `docs/adr/` already exists, continue from `max + 1`.
- **Superseding ADRs (post-review / `M2+`):** Never delete or renumber an existing ADR whose ID is referenced by `docs/standards/*` or `docs/milestones/*`. Append a new sequential `ADR-NNNN` (`Status: Accepted (Supersedes ADR-XXXX)`) and update the replaced ADR's `## Status` to `Superseded by ADR-NNNN`.

### 1:1 Command Parity & Greenfield Scaffolding
- Every local verification command in `AGENTS.md` (**Run**, **Test**, **Changed-code coverage**, **Lint**, **Type-check**) must match the exact command and flags run in CI.
- In **greenfield repos** where manifests or tool configs do not yet exist, include a clear note in `AGENTS.md` stating that the configured commands take effect once Milestone 1 scaffolds the project manifest and tooling.

---

## 5. System Design Guidance (`docs/architecture/system-design.md`)

Once the user approves the ADRs in Step 1, translate those decisions and `docs/prd.md` into `docs/architecture/system-design.md` using `assets/system-design-template.md`:

- **High-Level Architecture (Mermaid `flowchart`):** Show clients, services/modules, data stores, queues, and external integrations, with a component table traced to `ADR-NNNN`, `FR-#`, and `NFR-#`.
- **Data Model & Storage (Mermaid `erDiagram`):** Define entities, primary/foreign keys, indexes, constraints, and retention/audit rules. (If the system is stateless with no persistence, state `N/A — stateless` explicitly.)
- **API & Interface Contracts:** Document endpoints, CLI commands, or module/IPC boundaries with authz rules, input validation, response shapes, and error codes.
- **Key Flows & Failure Handling (Mermaid `sequenceDiagram`):** Visualize the primary happy path and specify non-happy-path behavior (timeouts, retries, idempotency, fallbacks, unauthorized access).
- **Milestone Scope Map:** Keep `M1` concrete and implementation-ready for `/implement-milestone`'s Zero-Decision Planning; sketch `M2+` boundaries without inventing unapproved PRD features. Later milestones (`M2+`) extend `docs/architecture/system-design.md` during `/implement-milestone` Step 1 if new tables or endpoints are needed.
