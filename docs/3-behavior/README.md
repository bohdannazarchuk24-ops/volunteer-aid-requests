# Lab 3 — Behavior

## Sequence diagram: UC1 Submit Aid Request

```mermaid
sequenceDiagram
    actor Requester
    participant Web as Web App
    participant API
    participant DB as Database
    participant Bot as Messenger Bot

    Note over Requester, Web: Requester selects categories and opens the request form (steps 1-2)
    Requester->>Web: submitAidRequest(categories, description, urgency, location)
    Web->>API: POST /aid-requests
    API->>DB: read requester active aid requests count and categories
    DB-->>API: rows

    alt missing or invalid fields (4a)
        API-->>Web: 400 Bad Request, invalid fields
        Web-->>Requester: highlights fields to fix
    else requester already has 3 active aid requests (4b)
        API-->>Web: 409 Conflict, active requests list
        Web-->>Requester: refuses request and shows active aid requests
    else request is allowed
        API->>DB: insert aid_requests (Open), aid_request_categories, and outbox row
        DB-->>API: saved
        API-->>Web: 201 Created, aid request
        Web-->>Requester: shows created aid request and status Open
    end

    Note over API, Bot: asynchronously, outside the request (BR-1 / 6a)
    API-)Bot: send new aid request notification
```

### How it follows the use case (UC1)

| Use case | In the diagram |
|---|---|
| Steps 1–2: choose categories and open the form | Covered by the top note; categories are loaded beforehand |
| Steps 3–4: submit details and validate / check BR-2 | `submitAidRequest(...)`, `POST /aid-requests`, read from `Database` |
| Extension 4a: missing or invalid fields | First `alt` branch: `400 Bad Request` |
| Extension 4b: already 3 active aid requests | Second `alt` branch: `409 Conflict` |
| Steps 5 and 7: store `Open` request and show it | Third `alt` branch: `insert`, `201 Created` |
| Step 6 and extension 6a: notify via Messenger Bot (BR-1) | `outbox` insert in the same transaction + async `-)` to `Messenger Bot` |

## State machine: AidRequest

```mermaid
stateDiagram-v2
    direction LR

    [*] --> Open : submit / queueNotification

    Open --> Claimed : claim [volunteerSpecifiedFulfillment] / notifyRequester
    Open --> Cancelled : cancel / notifyRequester
    Open --> Expired : after(72h) / notifyRequester

    Claimed --> InProgress : startWork / notifyRequester
    Claimed --> Open : release / notifyRequester
    Claimed --> Cancelled : cancel / notifyRequester

    InProgress --> Fulfilled : fulfill / notifyRequester
    InProgress --> Claimed : pause / notifyRequester

    Fulfilled --> [*]
    Cancelled --> [*]
    Expired --> [*]
```

## State-event table

| State \ Event | claim | cancel | startWork | release | fulfill | pause | after(72h) |
|---|---|---|---|---|---|---|---|
| **Open** | → Claimed [guard] | → Cancelled | reject | reject | reject | reject | → Expired |
| **Claimed** | reject (F2) | → Open or Cancelled (F1) | → InProgress | → Open | reject | reject | n/a |
| **InProgress** | reject | reject | reject | reject | → Fulfilled | → Claimed | n/a |
| **Fulfilled** | reject | reject | reject | reject | reject | reject | n/a |
| **Cancelled** | reject | reject | reject | reject | reject | reject | n/a |
| **Expired** | reject | reject | reject | reject | reject | reject | n/a |

*Note:* `n/a` — the 72-hour expiration timer runs only while the request is `Open`. `submit` creates the entity and has no row here[cite: 38].

## Findings

| # | Cell | What the table showed | Decision |
|---|---|---|---|
| **F1** | `Claimed × cancel` | In the first draft, cancelling a `Claimed` request jumped straight to `Cancelled`, dropping the volunteer without allowing re-opening. | Updated the state machine so `release` returns the request to `Open` (for another volunteer), while `cancel` cancels it and notifies the volunteer/requester. |
| **F2** | `Claimed × claim` | Two volunteers can open the same `Open` list and try to claim at once. | Reject the second claim with `409 Conflict`; enforce current-state check inside a DB transaction (BR-3). |
