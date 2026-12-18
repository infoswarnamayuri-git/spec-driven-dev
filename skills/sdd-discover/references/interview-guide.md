# PM/BA Interview Guide

Use this reference during the discovery interview to keep questioning structured, concrete, and consistent across all three interview styles.

## 1. Questioning Styles (Examples)

Always honor the style the user selected at the start:

- **With recommendations:**
  > **Question:** Who are the primary user roles for the MVP?  
  > **Recommended answer:** Two roles — *Admin* (configures rules and exports reports) and *Member* (submits requests and views status). *Why:* Keeps v1 permissions simple while separating setup from day-to-day use. Does this fit, or would you adjust it?
- **Open-ended:**
  > Walk me through how your team handles this today from start to finish—where do things slow down or break most often?
- **Hybrid:**
  > Use **Open-ended** for Areas 1–3 (problem, users, as-is vs. to-be process), then switch to **With recommendations** for Areas 4–10 (scope, non-goals, scale, privacy, compliance, integrations, metrics).

## 2. Core Areas & Probing Questions

1. **Business problem & target outcome:** What problem is this solving, why does it matter now, and what changes if it succeeds?
2. **Users, roles & expectations:** Who uses this directly or indirectly, and what does each role expect in their day-to-day flow?
3. **Current ("as-is") process, proposed ("to-be") improvement & user journey:** What tools/workarounds exist today (spreadsheets, email, WhatsApp, manual steps), what fails, how does the app measurably improve it, and what is the step-by-step end-to-end user journey (including role handoffs and decision points)?
4. **Scope (MVP boundaries):** What is the smallest end-to-end flow that delivers value on day one?
5. **Non-goals:** What tempting features are we explicitly leaving out of v1?
6. **Scale & performance:** How many users/records/requests per day or month, and what response time actually matters?
7. **Data sensitivity & privacy:** What PII, financial, or confidential data is stored, and who is allowed to see it?
8. **Compliance & retention:** Are there legal, audit, or data-retention rules (e.g., GDPR, HIPAA, SOC 2, 7-year retention)?
9. **Integrations & dependencies:** What existing tools, auth providers, or APIs must this connect to?
10. **Success metrics:** How will you measure success 30–90 days after launch (with concrete before/after numbers)?
11. **Assumptions, risks & constraints:** What could cause users not to adopt this, or what budget/timeline/operational constraints apply?

## 3. Challenging Vague Claims

When a user gives a hand-wavy answer, push back politely and make it testable:

| Vague claim | How to challenge it |
| :--- | :--- |
| "It should be fast" | "What does 'fast' mean for the key action—under 500 ms for search, or under 3 seconds for an export?" |
| "For everyone" | "Who is the *first* user group we must nail for v1, and who can wait?" |
| "Standard security" | "Does that mean SSO/email login + role-based access, or are there specific encryption/audit requirements?" |
| "Just like [App X], but better" | "Which specific pain point in [App X] is broken for your users today, and what are we leaving out?" |

## 4. Pre-Write Validation Summary Format

Before writing `docs/project-idea.md`, present this summary and ask the user to validate:

1. **Problem & Outcome**
2. **Users & Roles**
3. **As-Is vs. To-Be Process & Key User Journey** (include a quick Mermaid flow for multi-step/multi-role workflows)
4. **MVP Scope & Non-Goals**
5. **Scale, Data Sensitivity, Compliance & Integrations**
6. **Success Metrics, Risks & Constraints**
7. **Open Questions** (`None` or remaining items)
