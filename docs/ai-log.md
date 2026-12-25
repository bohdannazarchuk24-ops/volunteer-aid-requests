## Lab 1 — Requirements

- **Tool:** Gemini
- **What existed before:** My topic choice (*Volunteer aid requests*), draft README notes in Ukrainian/English, and initial ideas for business rules (24/7 availability and honest fulfillment status).
- **What I asked:** To help structure Lab 1 files from `starter.zip` and refine the problem statement, business rules, PlantUML diagram, and UC1 specification.
- **What I accepted:** Standardizing actor/use case names in English, structuring BR-1–BR-5, using `Submit Aid Request` as UC1 with extensions 4a/4b/6a, and placing `Messenger Bot` on the right as a supporting actor.
- **What I rejected / changed:** Edited the wording in the root `README.md` myself for clarity and tone.

 ## Lab 2 — Structure and data

- **Tool:** Gemini
- **What existed before:** Lab 1 artifacts (`README.md`, `use-case-diagram.puml`, UC1 specification) defining `Requester`, `Volunteer`, `AidRequest`, `Messenger Bot`, and business rules BR-1–BR-5.
- **What I asked:** To generate the Mermaid class diagram, ERD, mapping table, and constraints for `docs/2-structure/README.md` aligned with Lab 1.
- **What I accepted:** Adding `AidCategory` (many-to-many via `aid_request_categories`), `fulfillmentType` / `fulfillmentNote` for BR-4, nullable `volunteer_id` on `aid_requests`, and the technical `outbox` table for BR-1 notifications.
- **What I rejected / changed:** None.

## Lab 3 — Behavior

- **Tool:** Gemini
- **What existed before:** Lab 1 UC1 specification and Lab 2 domain model (`AidRequestStatus`: `Open`, `Claimed`, `InProgress`, `Fulfilled`, `Cancelled`, `Expired`).
- **What I asked:** To draft the sequence diagram, state machine, state-event table, and findings for `docs/3-behavior/README.md`.
- **What I accepted:** `alt` branches for 4a/4b, async `outbox` notification to `Messenger Bot`, and findings F1–F2.
- **What I rejected / changed:** Kept state names identical to Lab 2 (`InProgress` without spaces).
 
  ## Lab 4 — Architecture

- **Tool:** Gemini
- **What existed before:** Lab 1–3 artifacts (`AidRequest` life cycle, BR-1–BR-5, `outbox` table).
- **What I asked:** To draft Structurizr DSL (`workspace.dsl`), container responsibilities, and an ADR for `docs/4-architecture/`.
- **What I accepted:** Four-container layout (`Web App`, `API`, `Database`, `Outbox Worker`) and ADR-001 for transactional outbox delivery.
- **What I rejected / changed:** None.
  
  ## Lab 5 — Build and check

- **Tool:** Assistant
- **What existed before:** `src/db.py`, `src/domain.py`, `src/app.py`, `tests/test_aid_requests.py`, and Lab 1–4 docs.
- **What I asked:** To fill out `docs/5-build-and-check/README.md` following the course template and verify alignment with the models.
- **What I accepted:** File-to-model mapping table, `TRANSITIONS` excerpt, 6-row verdict table (`Convergence` / `Absence` / `Divergence`), and deferred-worker rationale.
- **What I rejected / changed:** Kept `outbox` worker and `72h` scheduler out of `src/` as intentional scope boundaries.
