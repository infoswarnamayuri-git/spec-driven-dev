# Code Review Report — [M# / Branch]

- **Milestone:** [M# or `N/A (branch review)`]
- **Baseline:** [`<sha-or-ref>`]
- **Head:** [`<head-sha>`] *(Working tree: [clean | N uncommitted file(s)])*
- **Verification Gate:** [READY_FOR_CODE_REVIEW | BLOCKED | Not applicable]
- **Review Verdict:** [APPROVED | CHANGES_REQUESTED]

## Standards & Security

<!-- List documented rule violations (CODE-NN / SEC-NN / TEST-NN / GIT-NN / AGENTS.md) and smell heuristics separately. Do not merge with Spec findings. -->

- **[SEVERITY]** `path/to/file.ext` (`RULE-ID` or `Smell: Name`): Concise description of issue and concrete fix.

*(Or: No Standards or Security findings.)*

## Spec & Architecture

<!-- List missing/partial FR-# / NFR-# / AC-X.Y behaviors, scope creep, Write Allowlist drift, and ADR-NNNN / system-design.md contract mismatches. -->

- **[SEVERITY]** `path/to/file.ext` (`FR-#` / `ADR-NNNN` / `Allowlist`): Concise description referencing the governing spec line.

*(Or: No Spec or Architecture findings.)*

## Summary & Next Step

- **Standards & Security:** [N] finding(s) ([counts by severity]; worst: [none | summary])
- **Spec & Architecture:** [N] finding(s) ([counts by severity]; worst: [none | summary])
- **Next Action:**
  - If `CHANGES_REQUESTED`: Run `/implement-milestone M#` to fix findings on the milestone branch, update `docs/milestones/m#-plan.md` Write Allowlist if new files are required, and re-run the 5-Step Fresh Verification Gate + `validate_milestone.py verify`.
  - If `APPROVED`: Proceed to `/implement-milestone M#+1` (or evolve scope via `/grill-my-idea` / `/generate-prd` for `v2`).
