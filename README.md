# Volunteer Aid Requests

Volunteer Aid Requests is a small system that helps civilians and military personnel request essential aid — such as food, clothes, and equipment — and connects them with volunteers who can fulfill those requests. Today, reaching volunteer services quickly is often difficult, and requesters frequently do not know whether the needed items are available or what is happening with their request. The system lets users submit requests at any time, tracks their status transparently, and notifies participants through a messenger bot.

| | |
|---|---|
| **Author** | Nazarchuk Bohdan, IPZ-32 |
| **Roles** | Requester, Volunteer |
| **Main use case** | UC1 Submit Aid Request |
| **Entity with a life cycle** | AidRequest: Open → Claimed → InProgress → Fulfilled (or Cancelled / Expired) |
| **External system** | Messenger Bot (simulated in Lab 5 by storing notifications in a database table) |

## Labs

| Lab | What is in it | Page |
|---|---|---|
| 1 — Requirements | use case diagram; the specification of one use case | [docs/1-requirements](docs/1-requirements/README.md) |
| 2 — Structure and data | class diagram; ERD; how one maps to the other | [docs/2-structure](docs/2-structure/README.md) |
| 3 — Behavior | one sequence diagram; one state machine with its state-event table | [docs/3-behavior](docs/3-behavior/README.md) |
| 4 — Architecture | C4 model: system context and container views; one decision record | [docs/4-architecture](docs/4-architecture/README.md) |
| 5 — Build and check | the code of the main use case, and the code compared with the models | [docs/5-build](docs/5-build/README.md) |

How AI was used: [docs/ai-log.md](docs/ai-log.md).

## Business rules

| # | Rule |
|---|---|
| BR-1 | A requester can submit an aid request at any time, even if the Messenger Bot is temporarily unavailable; the request is saved immediately, and notifications are sent later. |
| BR-2 | A requester can have at most 3 active aid requests (Open, Claimed, or In Progress) at the same time. |
| BR-3 | An aid request can be claimed by only one volunteer at a time. |
| BR-4 | A volunteer claiming a request must specify whether it can be fulfilled in full or partially, and the requester must be notified of every status change. |
| BR-5 | An Open aid request that is not claimed within 72 hours automatically becomes Expired. |
