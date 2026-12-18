# Product Requirements Document: [Project Name]

- **Status:** [Draft | Approved]
- **Date:** [YYYY-MM-DD]
- **Source:** [path to source idea file]
- **Version:** [v1]

---

## 1. Overview and problem statement

### Problem statement
<!-- Concise summary of the business/user problem, who experiences it, and why it matters. -->

### Product overview
<!-- High-level summary of what the product does and the target outcome. -->

---

## 2. Goals and success metrics

### Primary Metrics
| Metric | Baseline | Target | Measurement / Verification Method |
| :--- | :--- | :--- | :--- |
| [Primary metric name] | [Current baseline] | [Concrete target] | [How it is measured or verified] |

### Guardrail Metrics
| Guardrail Metric | Threshold / Bound | Measurement Method |
| :--- | :--- | :--- |
| [Guardrail metric name] | [Acceptable bound, e.g., <= X% error rate] | [How it is monitored] |

---

## 3. Non-goals

Explicitly out of scope for this version:
1. <!-- Out-of-scope item and where/when it is deferred, if stated in source. -->

---

## 4. Users and roles

| Role | Responsibilities & Permissions | Primary Expectation |
| :--- | :--- | :--- |
| [Role name] | [What this role can and cannot do] | [Core outcome this role expects] |

---

## 5. User stories with acceptance criteria

### Key User Journeys
<!-- For multi-step or multi-role workflows, include an end-to-end Mermaid flowchart/sequence diagram or numbered journey linking US-# IDs (or write "N/A — single-step workflow" if trivial). -->

### US-1: [Story Title]
**As a** [role], **I want to** [capability], **so that** [outcome].
- **AC-1.1** *(FR-1)*: **Given** [precondition], **When** [action], **Then** [observable result].

---

## 6. Functional requirements (`FR-#`)

<!-- Tag each requirement with priority [Must|Should|Could], milestone [M#], and user story [US-#]. -->
- **FR-1** `[Must]` `[M1]` `[US-1]`: [Actor/system] shall [concrete, objectively verifiable behavior].

---

## 7. Non-functional requirements (`NFR-#`)

<!-- Cover performance, availability, security, compliance, and scalability with measurable targets. -->
- **NFR-1** *(Performance)*: [System/action] shall [measurable target under defined conditions].

---

## 8. Integrations and data

### External integrations
| Integration | Purpose | Auth / Mechanism | Failure / Fallback |
| :--- | :--- | :--- | :--- |
| [External system or API] | [Why it is needed] | [Auth method / protocol] | [Expected behavior if unavailable] |

### Data handled, classification & lifecycle
| Data Asset | Classification | Storage & Encryption | Retention & Deletion |
| :--- | :--- | :--- | :--- |
| [Data type] | [Public / Internal / Confidential / PII] | [Where stored & encryption expectations] | [Retention period & deletion trigger] |

---

## 9. Assumptions and constraints

### Constraints
- <!-- Hard technical, platform, budget, or operational constraints from source. -->

### Assumptions
- <!-- Key assumptions stated or flagged in source. -->

---

## 10. Risks and dependencies

| Risk / Dependency | Impact | Mitigation |
| :--- | :--- | :--- |
| [Risk or external dependency] | [What breaks or degrades if triggered] | [Planned mitigation from source or flagged for design] |

---

## 11. Milestones

Thin vertical slices delivering end-to-end user value (not horizontal technical layers):

1. **M1 — [Milestone Title]**
   - **Covers:** `FR-1`, `NFR-1`
   - **End-to-end value:** <!-- What a user can accomplish end-to-end once M1 ships. -->

---

## 12. Gaps

<!-- Write "None" when all gaps are resolved; otherwise list each gap with the section it affects. -->
None
