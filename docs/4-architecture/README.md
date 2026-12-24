# Lab 4 — Architecture

## C4 views

- System Context: ![System Context](context.svg) (source: [workspace.dsl](workspace.dsl))
- Containers: ![Containers](containers.svg) (source: [workspace.dsl](workspace.dsl))

## Containers

| Container | Responsibility | Technology | Talks to |
|---|---|---|---|
| **Web App** | UI for submitting, tracking, cancelling, browsing, claiming, and fulfilling requests | TypeScript / React | API |
| **API** | Validates inputs, enforces BR-2/BR-3/state transitions, writes domain + `outbox` atomically | Python / FastAPI | Database |
| **Database** | Persists `requesters`, `volunteers`, `aid_categories`, `aid_requests`, `aid_request_categories`, `outbox` | PostgreSQL / SQLite | — |
| **Outbox Worker** | Dispatches queued notifications from `outbox` and records `sent_at` (supports BR-1) | Background Worker | Database, Messenger Bot |

## Architecture Decision Record

- [ADR-001: Transactional Outbox for Messenger Bot Notifications](adr-001-outbox-notifications.md)
