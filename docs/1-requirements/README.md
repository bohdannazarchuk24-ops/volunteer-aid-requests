# Lab 1 — Requirements

## Use case diagram

![Use case diagram](use-case-diagram.svg)

Source: [use-case-diagram.puml](use-case-diagram.puml)

| Actor | Kind | What they want from the system |
|---|---|---|
| Requester | primary, a person | submit an aid request, track its status, and cancel it if it is no longer needed |
| Volunteer | primary, a person | browse open requests, claim a request (specifying full or partial fulfillment), and mark it as fulfilled |
| Messenger Bot | supporting, an external system | deliver notifications about new requests and status changes to participants |

## Use case specification: UC1 Submit Aid Request

| Field | Content |
|---|---|
| **Primary actor** | Requester |
| **Level** | user goal |
| **Precondition** | The requester is signed in. |
| **Success guarantee** | An aid request with the status `Open` is stored for this requester. A notification for available volunteers is queued and will be sent via Messenger Bot. |

### Main success scenario

1. Requester chooses to submit a new aid request.
2. System requests the aid category (food, clothes, equipment), description, urgency level, and city/location.
3. Requester provides the details and submits the request.
4. System checks that all required fields are filled and that the requester has fewer than 3 active aid requests (BR-2).
5. System stores the aid request with the status `Open`.
6. System queues a notification for available volunteers via Messenger Bot.
7. System shows the requester the created aid request and its status.

### Extensions

- **4a.** Required details are missing or invalid: System informs the requester which fields must be corrected. The use case continues at step 2.
- **4b.** The requester already has 3 active aid requests (`Open`, `Claimed`, or `InProgress`): System refuses the new request and shows the existing active requests. The use case ends.
- **6a.** Messenger Bot cannot be reached now: System keeps the aid request as `Open` and queues the notification to be sent later (BR-1). The use case continues at step 7.

**Words used above.** *Active aid request* — an aid request whose status is `Open`, `Claimed`, or `InProgress`. *Open aid request* — a newly submitted request that has not yet been claimed by a volunteer.
