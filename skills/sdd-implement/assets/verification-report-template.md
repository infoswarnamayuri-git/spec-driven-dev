# Milestone [M#] Verification Report: [Milestone Title]

- **Milestone:** [M#]
- **Plan:** [docs/milestones/m#-plan.md](m#-plan.md)
- **Baseline:** [<40-char git SHA or INITIAL_COMMIT or NO_GIT>]
- **Verified At:** [YYYY-MM-DD]
- **Gate Verdict:** [READY_FOR_CODE_REVIEW | BLOCKED]

---

## 1. Requirement Traceability Matrix

| Requirement | Task(s) | Implementation File(s) | Test / Verification Evidence | Status |
| :--- | :--- | :--- | :--- | :--- |
| `FR-1` | `T1` | `path/to/impl.ext` | `path/to/test.ext::test_fr1_example` | `PASS` |
| `NFR-1` | `T1` | `path/to/impl.ext` | `Manual/Device: ...` | `PASS` |

---

## 2. Scope & File Boundary Check

- **Write Allowlist Compliance:** [PASS — all changed/untracked files within Write Allowlist | FAIL — violations listed]
- **PRD / ADR Drift:** None
- **Changed Files (`git diff --name-only <baseline>..HEAD`):**
  - `path/to/impl.ext`

---

## 3. Fresh Verification Evidence

Every command below was executed fresh on the final code after all edits:

| Check | Command | Exit Code | Key Output / Summary |
| :--- | :--- | :--- | :--- |
| **Tests** | `[exact test command]` | `0` | `[e.g., 42 passed in 1.8s]` |
| **Changed-code coverage** | `[exact coverage command]` | `0` | `[e.g., 94.2% diff coverage (>= 80%)]` |
| **Lint** | `[exact lint command]` | `0` | `[e.g., 0 errors, 0 warnings]` |
| **Type-check** | `[exact type-check command]` | `0` | `[e.g., Success: no issues found]` |
| **Security (deps + SAST)** | `[exact security command(s)]` | `0` | `[e.g., 0 vulnerabilities, 0 high/medium issues]` |

### Manual / Device Verification (if applicable)
- **Item:** None
- **Status:** `N/A`
- **Evidence / Instructions:** N/A

---

## 4. Blocking Issues (if `BLOCKED`)

- None
