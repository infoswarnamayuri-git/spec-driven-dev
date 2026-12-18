# Milestone Implementation Guide

Reference guide for planning, executing, and verifying a single thin-vertical-slice Milestone (`M#`) with zero silent drift and full traceability.

---

## 1. The Two Iron Laws

### Iron Law 1: Strict TDD (`RED -> GREEN -> REFACTOR`)
- **No production code without a failing test first.** Every behavioral change starts by writing or updating a test that references its target `FR-#` / `NFR-#` ID and fails for the expected reason (`RED`).
- Write the minimal implementation to make the test pass (`GREEN`), then clean up without changing behavior (`REFACTOR`) while keeping all tests green.
- **Exception (`Manual/Device` only):** Tasks whose verification is inherently non-unit-testable (e.g., physical-device microphone capture, release APK/AAB signing, Play Console configuration, or deployment documentation) must declare explicit `Manual/Device:` verification steps in the plan and record `PASS` or `PENDING_MANUAL` with evidence/instructions in the verification report.

### Iron Law 2: Fresh Verification Evidence
- **Never claim a check passes from memory, prior tasks, or partial runs.**
- Before reporting milestone completion, run every required command from `AGENTS.md` and `docs/standards/security.md` **fresh on the final code** after all edits are complete.
- Record the exact command, exit code, and key output summary (e.g., pass/fail counts, coverage percentage, zero-warning confirmation) in `docs/milestones/m#-verification.md`.

---

## 2. Zero-Decision Planning & Write Allowlist

### Zero-Decision Rule
Every task (`T1..Tn`) in `docs/milestones/m#-plan.md` must be concrete enough that an engineer (or subagent) can implement it without inventing architecture, filenames, or error behavior:
- **Exact paths:** List the exact files to create, modify, or delete.
- **Explicit behavior & boundaries:** Specify inputs, outputs, error responses, and state transitions rather than vague goals ("set up backend", "add validation").
- **Non-Happy-Path Coverage:** Every automated task must specify at least one non-happy-path test case covering relevant failure modes:
  - **Empty:** Empty list, missing optional field, zero-byte file.
  - **Error:** Malformed payload, network/I/O failure, checksum mismatch.
  - **Boundary:** Max length, timeout, rate limit, min/max numeric bounds.
  - **Unauthorized:** Missing/invalid token, wrong role (`401`/`403`).
  - **Offline / Retry:** Disconnected state, idempotent retry, resume after interruption.

### Write Allowlist (`Create` / `Modify` / `Delete`)
- Section 2 of `docs/milestones/m#-plan.md` defines the exact **Write Allowlist** for the milestone.
- `docs/milestones/m#-plan.md` and `docs/milestones/m#-verification.md` are always implicitly allowed.
- **Halt on Drift:** If implementation reveals that a file outside the Write Allowlist must be touched—or that an unapproved third-party dependency, a change to `docs/prd.md`, an `ADR-NNNN` change, or a `docs/architecture/system-design.md` contract/schema change is needed—**stop immediately** and ask the user to approve an updated plan/PRD/ADR/design before editing.

---

## 3. `FR-#` Test Linkage Across Stacks & `Manual/Device` Handling

Every automated test must visibly link to the `FR-#` (or `NFR-#`) ID(s) it verifies per `docs/standards/testing.md`:

| Stack | Recommended `FR-#` Linkage Pattern |
| :--- | :--- |
| **Python (`pytest`)** | Test name or docstring: `def test_fr4_rejects_join_without_consent():` or `"""Verifies FR-4: ..."""` |
| **TypeScript (`vitest` / `jest`)** | `describe("FR-4: Consent Gate", () => { it("blocks join when consent is false", ...) })` |
| **Kotlin / Java (`JUnit`)** | `@Test fun \`FR-4 blocks join without consent\`()` or KDoc `// Verifies FR-4` |
| **Go (`go test`)** | `func TestFR4_RejectsJoinWithoutConsent(t *testing.T)` |
| **Rust (`cargo test`)** | `#[test] fn fr4_rejects_join_without_consent()` |

### `Manual/Device` Verification Rules
- Use `Manual/Device:` only when automated unit/integration tests cannot exercise the requirement (e.g., physical hardware sensors, OS foreground service notifications on real devices, signed store uploads).
- Every `Manual/Device` item in `docs/milestones/m#-verification.md` must have:
  - **Status:** `PASS` (verified on device/environment with observed output) or `PENDING_MANUAL` (awaiting human/device execution, with exact step-by-step instructions).
  - **Evidence / Instructions:** Non-empty log, screenshot/output summary, or reproducible verification checklist.

---

## 4. Legacy PRD Compatibility & Contradiction Auditing

### Legacy PRDs (without `[M#]` tags)
- Newer PRDs tag every `FR-#` line with `[M#]` (e.g., `- **FR-1** \`[Must]\` \`[M1]\` \`[US-1]\`: ...`) and list `**Covers:** \`FR-1\`, ...` in Section 11.
- Legacy PRDs (created before `[M#]` tagging) may omit `[M#]` tags on `FR-#` lines and describe milestones in prose under Section 11.
- When working with a legacy PRD:
  - Derive the `M#` `FR-#`/`NFR-#` scope explicitly in Section 1 of `docs/milestones/m#-plan.md` and confirm it with the user during the Step 1 Approval Gate.
  - `validate_milestone.py plan` emits a backward-compatible `WARN` (not an `ERROR`) when `[M#]` tags are absent from `docs/prd.md`, while still validating that all referenced `FR-#`/`NFR-#` IDs exist in the PRD and that `§12 Gaps` has no unresolved blockers.

### Contradiction Auditing (Before Writing Code)
During `Before starting` and `Step 1`, audit for contradictions across all governing artifacts:
1. **PRD vs. ADRs & System Design:** Does an ADR or `docs/architecture/system-design.md` conflict with an `FR-#`, `NFR-#`, or constraint in `docs/prd.md`?
2. **ADRs vs. System Design / Standards / `AGENTS.md`:** Do `docs/architecture/system-design.md`, `docs/standards/*` rules, and `AGENTS.md` commands match the tooling and boundaries chosen in `docs/adr/*.md`?
3. **PRD `§12 Gaps`:** Are there unresolved gaps affecting `M#`?
4. **Brownfield code vs. Plan:** Does existing code already implement, rename, or contradict an assumption in the plan?

If any contradiction is found, **halt and surface it to the user** before writing code—never resolve contradictions silently.

---

## 5. Post-Review Iteration & Traceability Preservation

When `/sdd-code-review <baseline>` or post-milestone product validation surfaces changes:

1. **Preserve completed audit trails:** Do not rewrite or delete completed `docs/milestones/m#-plan.md` or `docs/milestones/m#-verification.md` records for shipped milestones. If an in-scope review fix occurs before merge, update the active milestone's plan/allowlist if needed and re-run the 5-Step Fresh Verification Gate + `validate_milestone.py verify`.
2. **Never renumber or reuse shipped IDs:**
   - **PRD (`FR-#` / `NFR-#`):** When evolving `docs/prd.md` to `v2` (either in-place with `Version: v2` or as `docs/prd-v2.md`), keep shipped IDs immutable. Mark retired requirements `[Deprecated]` or `[Superseded by FR-X]` and append new requirements sequentially (`FR-N+1`, ...). `validate_milestone.py plan` skips `[Deprecated]`/`[Superseded]` lines when enforcing `[M#]` completeness while still verifying references.
   - **ADRs (`ADR-NNNN`):** Never delete or renumber existing ADRs. Append new sequential ADRs starting at `max + 1`, mark replaced ADRs `Status: Superseded by ADR-NNNN`, and re-run `validate_architecture.py` if `docs/architecture/system-design.md`, `docs/standards/*`, `AGENTS.md`, or CI config changed.
3. **Extend System Design explicitly in `M2+`:** When a subsequent milestone introduces new tables, entities, or endpoints, propose the `docs/architecture/system-design.md` update in Step 1 for approval and include `docs/architecture/system-design.md` in the milestone's Write Allowlist.
