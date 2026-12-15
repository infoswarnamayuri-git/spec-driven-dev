# System Design: [Project Name]

- **Status:** [Draft | Approved]
- **Date:** [YYYY-MM-DD]
- **Source:** [docs/prd.md](../prd.md)
- **Governing ADRs:** [docs/adr/](../adr/) (`ADR-0001`, ...)

---

## 1. High-Level Architecture

<!-- Replace with a concrete Mermaid component/deployment diagram showing clients, services, databases, queues, and external integrations. -->

```mermaid
flowchart TD
    Client["[Client / UI]"] --> API["[API / App Server]"]
    API --> DB[("[Primary Database]")]
```

### Component Responsibilities

| Component | Responsibility | Traces To |
| :--- | :--- | :--- |
| `[Component Name]` | `[Concrete responsibility and boundary]` | `ADR-0001`, `FR-1`, `NFR-1` |

---

## 2. Data Model & Storage

<!-- Include a Mermaid erDiagram and entity/table specs. If the project is stateless with no persistence, state "N/A — stateless" and explain why. -->

```mermaid
erDiagram
    ENTITY_A ||--o{ ENTITY_B : has
    ENTITY_A {
        string id PK
        datetime created_at
    }
```

### Entities, Indexes & Lifecycle

| Entity / Table | Key Fields (PK / FK) | Indexes & Constraints | Retention & Audit | Traces To |
| :--- | :--- | :--- | :--- | :--- |
| `[entity_name]` | `id` (PK), `[fk_id]` (FK) | `[unique / composite indexes]` | `[retention & audit rule]` | `ADR-0002`, `FR-1`, `NFR-2` |

---

## 3. API & Interface Contracts

<!-- Document REST/GraphQL/RPC endpoints, CLI commands, or internal module boundaries. If no external API exists, state "N/A — [reason]". -->

| Interface / Endpoint | Method / Trigger | AuthZ Rule | Request / Input | Response / Output | Error Codes | Traces To |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `[e.g., POST /api/v1/items]` | `[HTTP POST]` | `[Authenticated role]` | `[Key fields & validation]` | `[201 + payload shape]` | `[400, 401, 409]` | `ADR-0003`, `FR-1` |

---

## 4. Key Flows & Failure Handling

<!-- Include at least one Mermaid sequenceDiagram for the primary happy path and document non-happy-path behavior (timeouts, retries, idempotency, fallbacks). -->

```mermaid
sequenceDiagram
    actor User
    participant App
    participant Store
    User->>App: [Primary action]
    App->>Store: [Persist / query]
    Store-->>App: [Result]
    App-->>User: [Observable response]
```

### Failure & Edge-Case Behavior

| Scenario | Trigger | System Behavior (Retry / Fallback / Error) | Traces To |
| :--- | :--- | :--- | :--- |
| `[e.g., Downstream timeout]` | `[External API > 3s]` | `[Retry with backoff or return 503 + structured error]` | `ADR-0004`, `NFR-3` |

---

## 5. Milestone Scope Map

<!-- Keep M1 concrete and complete; outline M2+ additions without inventing unapproved PRD scope. -->

| Milestone | Components / Entities / Interfaces Introduced | Deferred to Later Milestones |
| :--- | :--- | :--- |
| `M1` | `[Core vertical slice components, tables, endpoints]` | `[M2+ items]` |
