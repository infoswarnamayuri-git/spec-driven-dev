# PRD Authoring Guide

Reference guide for producing strictly sourced, testable, traceable Product Requirements Documents (`docs/prd.md`) from `docs/project-idea.md`.

---

## 1. Bad (Fluff) vs. Good (Testable) Requirements

Every `FR-#`, `NFR-#`, and Acceptance Criterion (`AC-X.Y`) must be objectively verifiable (clear pass/fail). Reject vague adjectives unless the source idea defines a concrete threshold.

| Bad (Fluff — rejected) | Good (Testable — objective pass/fail) |
| :--- | :--- |
| "The app should be fast." | `NFR-1 (Performance): Search results shall render within <= 500 ms at p95 for up to 10,000 records.` |
| "Users can easily export their data." | `FR-4 [Must] [M1] [US-2]: Users shall be able to export filtered records as a UTF-8 CSV file with a valid header row.` |
| "The system must be secure." | `NFR-3 (Security): All client-server traffic shall use HTTPS/TLS; unauthenticated requests to protected endpoints shall return HTTP 401.` |
| "Handle errors gracefully." | `AC-2.2 (FR-5): Given an expired session token, When the user submits the form, Then the UI displays a re-authentication prompt without discarding unsaved form fields.` |
| "Support lots of users." | `NFR-4 (Scalability): The system shall support 500 concurrent active users and 50 requests/second without exceeding the p95 latency target.` |
| "Reliable uploads." | `NFR-2 (Reliability): >= 98% of completed recordings shall upload and persist successfully, including after mid-session network drops.` |

---

## 2. Anti-Weeds Altitude Rules

Keep `docs/prd.md` at the **product & behavioral altitude** (*what* the system must do and *why*), leaving implementation choices (*how*) to `/architecture-and-standards`.

- **Stay out of the weeds:** Do NOT specify database table schemas, ORM/framework choices, internal class/module names, state-management libraries, or internal REST/GraphQL route paths unless the source `docs/project-idea.md` explicitly mandates them as a hard constraint.
- **Specify observable contracts:** Describe user-visible inputs, outputs, state transitions, error/fallback behaviors, retention windows, data classifications, and measurable SLAs.
- **Never invent:** If the source idea does not state a metric target, retention rule, or role permission, do NOT guess—log it in `12. Gaps` and write `None specified in source — see Gaps.` in the affected section.

---

## 3. Traceability Rules (`US-#` / `FR-#` / `NFR-#` / `M#`)

Maintain an unbroken bidirectional chain from user value down to implementation and tests:

1. **Key User Journeys (`§5`) -> User Stories (`US-#`) -> Functional Requirements (`FR-#`):**
   - For multi-step or multi-role products, open `5. User stories with acceptance criteria` with a **Key User Journeys** subsection (a concise Mermaid `flowchart LR` or numbered step flow) connecting `US-#` stories across screens, roles, or states—strictly at the behavioral altitude (no internal routes or DB tables) and sourced only from `docs/project-idea.md`.
   - Each User Story (`### US-1: ...`) has `Given / When / Then` Acceptance Criteria (`AC-1.1`, `AC-1.2`, ...).
   - Every `AC-X.Y` explicitly cites the `FR-#` it verifies (e.g., `**AC-1.1** *(FR-1)*: **Given** ..., **When** ..., **Then** ...`).
2. **Functional Requirements (`FR-#`) Tags:**
   - Number `FR-1`, `FR-2`, ... sequentially without gaps or duplicates.
   - Tag every `FR-#` with:
     - **Priority:** `[Must]`, `[Should]`, or `[Could]`
     - **Milestone:** `[M1]`, `[M2]`, ...
     - **User Story:** `[US-1]`, `[US-2]`, ...
   - *Example:* `- **FR-1** [Must] [M1] [US-1]: The system shall ...`
3. **Non-Functional Requirements (`NFR-#`):**
   - Number `NFR-1`, `NFR-2`, ... sequentially without gaps or duplicates.
   - Include category in parentheses—e.g., `(Performance)`, `(Reliability)`, `(Security)`, `(Compliance)`, `(Scalability)`, `(Availability)`—and a measurable threshold.
4. **Milestones (`M#`):**
   - Every Milestone in `11. Milestones` must be a **thin vertical slice** delivering end-to-end user value (never horizontal layers like "M1: Database, M2: API, M3: UI").
   - List the exact `FR-#` and `NFR-#` IDs covered by each Milestone (`**Covers:** FR-1, FR-2, NFR-1`).
5. **Downstream Consumption:**
   - `/architecture-and-standards` maps ADRs and `docs/standards/*` rules to `FR-#` / `NFR-#` IDs.
   - `/implement-milestone` builds one `M#` slice at a time and links every test to `FR-#` IDs.
6. **Versioning (`v2+`):**
   - When evolving an existing PRD after milestone review (`docs/prd-v2.md` or updating `docs/prd.md` with `Version: v2`), **never reuse or renumber existing `FR-#` / `NFR-#` IDs**. Mark retired requirements `[Deprecated]` or `[Superseded by FR-X]` (keeping their original ID and priority/milestone/story tags) and append new IDs sequentially so existing tests and `m#-verification.md` audit trails stay intact.

---

## 4. Non-Happy-Path State Checklist

Review every core user flow against these 5 non-happy-path states. Where the source `docs/project-idea.md` defines behavior, capture it as an `FR-#` or `AC-X.Y`; where it is relevant but unspecified, log a Gap in `12. Gaps`:

- [ ] **Empty:** First-run state, zero search results, empty lists/queues (what is shown and what action is offered?).
- [ ] **Error:** Invalid input, failed external integration, server/processing failure (what message, retry, or fallback is provided?).
- [ ] **Offline / Degraded Network:** Mid-action disconnect, timeout, or partial upload (does local state persist, retry, or block?).
- [ ] **Unauthorized / Unauthenticated:** Missing permissions, expired session, wrong role accessing a restricted action (e.g., Node vs. Host).
- [ ] **Boundary & Limits:** Maximum file size, max session duration, max concurrent users/rooms, min/max numeric inputs, duplicate submissions.

---

## 5. Pre-Write Summary & Source Reconciliation Format

Before writing `docs/prd.md`, present this summary to the user for approval:

1. **Source Reconciliation:** Confirm all 11 sections of `docs/project-idea.md` are accounted for (mapped to PRD sections or logged in `12. Gaps`), with zero invented requirements.
2. **Problem & Goals:** 1–2 sentence overview + Primary & Guardrail metrics count.
3. **Users, Stories & Requirements:** Roles count, `US-#` count, `FR-#` count (`Must`/`Should`/`Could` breakdown), `NFR-#` count.
4. **Milestones:** List `M1..Mn` thin vertical slices and which `FR-#`s each covers.
5. **Gaps (`12. Gaps`):** `None` or the exact list of unresolved items to surface.
