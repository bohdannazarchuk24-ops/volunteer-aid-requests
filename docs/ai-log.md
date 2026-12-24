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
