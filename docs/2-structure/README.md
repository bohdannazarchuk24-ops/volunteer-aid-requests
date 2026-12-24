# Lab 2 — Structure and data

## Class diagram (domain model)

```mermaid
classDiagram
    direction LR

    class Requester {
        name
        phone
        city
    }

    class Volunteer {
        name
        phone
        city
    }

    class AidCategory {
        name
        description
    }

    class AidRequest {
        description
        urgency
        location
        createdAt
        status : AidRequestStatus
        fulfillmentType : FulfillmentType
        fulfillmentNote
    }

    class AidRequestStatus {
        <<enumeration>>
        Open
        Claimed
        InProgress
        Fulfilled
        Cancelled
        Expired
    }

    class FulfillmentType {
        <<enumeration>>
        Full
        Partial
    }

    Requester "1" -- "0..*" AidRequest : submits
    Volunteer "0..1" -- "0..*" AidRequest : claims
    AidRequest "0..*" -- "1..*" AidCategory : includes
    AidRequest ..> AidRequestStatus
    AidRequest ..> FulfillmentType
```

### How to read it

- A **Requester** submits any number of **AidRequests** over time; each aid request is submitted by exactly one requester.
- A **Volunteer** claims any number of **AidRequests**; an aid request is claimed by zero or one volunteer (zero while it is `Open`, one once it is `Claimed` / `InProgress` / `Fulfilled`).
- An **AidRequest** includes one or more **AidCategories** (food, clothes, equipment, etc.); a category can belong to any number of aid requests (many-to-many).
- There is no composition in this model on purpose: an aid request must remain in history even if a requester or volunteer stops using the system.
- A rule that the diagram cannot show: a requester can have at most 3 active aid requests (`Open`, `Claimed`, or `InProgress`) at the same time (BR-2).

## ERD

```mermaid
erDiagram
    requesters ||--o{ aid_requests : submits
    volunteers |o--o{ aid_requests : claims
    aid_requests ||--|{ aid_request_categories : includes
    aid_categories ||--o{ aid_request_categories : groups

    requesters {
        integer id PK
        text name
        text phone UK
        text city
    }

    volunteers {
        integer id PK
        text name
        text phone UK
        text city
    }

    aid_categories {
        integer id PK
        text name UK
        text description
    }

    aid_requests {
        integer id PK
        integer requester_id FK
        integer volunteer_id FK
        text description
        text urgency
        text location
        text created_at
        text status
        text fulfillment_type
        text fulfillment_note
    }

    aid_request_categories {
        integer aid_request_id PK, FK
        integer aid_category_id PK, FK
    }

    outbox {
        integer id PK
        text recipient
        text message
        text created_at
        text sent_at
    }
```

*Note:* `outbox` holds notifications waiting to be delivered via Messenger Bot (supporting BR-1). It is a technical table, so it appears in the ERD and not in the domain class diagram.

## From the class diagram to the ERD

| In the class diagram | In the ERD | Rule used |
|---|---|---|
| `class Requester`, `Volunteer`, `AidCategory`, `AidRequest` | tables `requesters`, `volunteers`, `aid_categories`, `aid_requests` | A class becomes a table; its name is plural and `snake_case` |
| (domain classes have no identifiers) | `id PK` in each entity table | Every table needs a primary key so other tables can reference a row |
| `AidRequest.createdAt`, `fulfillmentType`, `fulfillmentNote` | `created_at`, `fulfillment_type`, `fulfillment_note` | Attributes become columns (`camelCase` → `snake_case`) |
| `Requester.phone`, `Volunteer.phone`, `AidCategory.name` | `UK` | Values that must not repeat become unique keys |
| `Requester "1" -- "0..*" AidRequest` | `aid_requests.requester_id FK` (NOT NULL) | One-to-many: the foreign key goes on the "many" side |
| `Volunteer "0..1" -- "0..*" AidRequest` | `aid_requests.volunteer_id FK` (nullable) | Optional one-to-many: the foreign key is on the "many" side and may be empty while `Open` |
| `AidRequest "0..*" -- "1..*" AidCategory` | join table `aid_request_categories (aid_request_id, aid_category_id)` | Many-to-many: a join table with a composite primary key of two foreign keys |
| `status : AidRequestStatus`, `fulfillmentType : FulfillmentType` | `aid_requests.status`, `aid_requests.fulfillment_type` | An enumeration becomes a `text` column with a fixed list of allowed values |

## Rules that the keys cannot enforce

- **At most 3 active aid requests per requester (BR-2):** primary, unique, and foreign keys cannot count active rows with a specific status. This will be enforced in the application code inside the same transaction when submitting a request (checked before `INSERT`).
- **At least one category per aid request (`1..*`):** a foreign key cannot enforce that a parent row has at least one child row in `aid_request_categories`. The code that creates an aid request must insert its categories in the same transaction.
- **Valid `status` and `fulfillment_type` values:** enforced by `CHECK` constraints in the database schema (`src/db.py` in Lab 5).
