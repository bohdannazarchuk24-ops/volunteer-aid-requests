# ADR-001: Transactional Outbox for Messenger Bot Notifications

- **Status:** Accepted
- **Context:** Requesters must be able to submit aid requests and receive updates at any time (BR-1), even if `Messenger Bot` is rate-limited, slow, or temporarily unavailable. Calling the bot synchronously inside `POST /aid-requests` risks losing notifications or failing valid requests.
- **Decision:** Persist domain changes (`aid_requests`, `aid_request_categories`) and notification payloads (`outbox`) in the same database transaction. An `Outbox Worker` delivers pending messages asynchronously and updates `sent_at` (simulated in Lab 5 by storing rows in `outbox`).
- **Consequences:** Requests are never lost due to transient bot outages, though delivery is at-least-once and requires idempotent handling on the consumer side.
