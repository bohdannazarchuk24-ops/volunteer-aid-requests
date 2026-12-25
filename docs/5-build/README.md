# Lab 5 — Build and check

## What was built

Implemented the vertical slice for `UC1` (submitting an aid request) and core lifecycle transitions (`claim`, `release`, `startWork`, `fulfill`, `cancel`, `pause`, `expire`) from application entry points down to SQLite with transactional `outbox` writes.

| File | What it is | Model it follows |
|---|---|---|
| `src/db.py` | SQLite connection setup, schema, `CHECK` constraints, and `outbox` table | Lab 2 ERD and `AidRequestStatus` / `FulfillmentType` enumerations |
| `src/domain.py` | Transition table, domain error type, and state-lookup helper | Lab 3 state machine and state-event table |
| `src/app.py` | Transactional `submit_aid_request` and `transition_aid_request` with `BR-2`/`BR-3` guards | Lab 1 UC1, Lab 3 sequence diagram, Lab 4 ADR-001 (`outbox`) |
| `tests/test_aid_requests.py` | Automated tests for creation, `BR-2` cap, double-claim conflict, and `release` | Lab 1 UC1 extensions `4a`/`4b` and Lab 3 findings `F1`/`F2` |

## How to run it

Requires **Python 3.11+** (or 3.10+) and `pytest` for running the test suite.

```bash
python -c "from src.db import get_connection, init_db; from src.app import submit_aid_request; conn = get_connection(); init_db(conn); req_id = conn.execute(\"INSERT INTO requesters (name, phone, city) VALUES ('Olena', '+380500000001', 'Ivano-Frankivsk')\").lastrowid; cat_id = conn.execute(\"INSERT INTO aid_categories (name, description) VALUES ('Food', 'Food supplies')\").lastrowid; conn.commit(); print(submit_aid_request(conn, requester_id=req_id, category_ids=[cat_id], description='Warm meals', urgency='high', location='Center'))"
```

```bash
pytest -q
```

- **Success example:** `submit_aid_request(..., description="Warm meals", urgency="high", location="Center")` inserts `aid_requests` with `status="Open"`, links categories, queues one row in `outbox`, and returns `{"id": 1, "status": "Open", "categories": [1]}`.
- **Refused example:** Calling `submit_aid_request` for a requester who already has 3 active requests (`Open`, `Claimed`, `InProgress`) raises `DomainError(409, "Requester already has 3 active aid requests.")` without inserting a row or `outbox` entry.

## The state machine in the code

Transitions are decided in one place: `TRANSITIONS` and `next_state` in `src/domain.py`.

```python
TRANSITIONS: dict[tuple[str, str], str] = {
    ("Open", "claim"): "Claimed",
    ("Open", "cancel"): "Cancelled",
    ("Open", "expire"): "Expired",
    ("Claimed", "startWork"): "InProgress",
    ("Claimed", "release"): "Open",
    ("Claimed", "cancel"): "Cancelled",
    ("InProgress", "fulfill"): "Fulfilled",
    ("InProgress", "pause"): "Claimed",
}
```

## Code against the models

| # | In the models | In the code | Verdict | Decision |
|---|---|---|---|---|
| 1 | `AidRequestStatus` has 6 states (`Open`, `Claimed`, `InProgress`, `Fulfilled`, `Cancelled`, `Expired`) | Enforced via SQLite `CHECK` constraint and `TRANSITIONS` | Convergence | Keep as is |
| 2 | `BR-2`: max 3 active requests per requester | Checked via `COUNT(*)` inside `submit_aid_request` transaction | Convergence | Keep as is |
| 3 | `BR-3` / `F2`: single volunteer claim | Checked `status == 'Open'` and `volunteer_id IS NULL` before `claim` | Convergence | Keep as is |
| 4 | `F1`: `release` returns `Claimed` to `Open` | `("Claimed", "release"): "Open"` clears `volunteer_id` and fulfillment fields | Convergence | Keep as is |
| 5 | Lab 4 `Outbox Worker` dispatches rows and sets `sent_at` | Rows are inserted into `outbox` with `sent_at = NULL`, no worker loop | Absence | Accept — background worker is deferred outside the vertical slice |
| 6 | Lab 3 state machine uses `after(72h)` timer event | Code uses explicit `"expire"` event without automatic clock/scheduler | Divergence | Accept — timer trigger is injected by caller/tests in the slice |

**What the comparison showed.** The core domain rules (`BR-2`, `BR-3`, `InProgress` naming, and `release` behavior) match the models closely. The only gaps are operational automation outside the vertical slice — background `outbox` delivery and wall-clock `72h` scheduling — which are intentionally left for later integration rather than altering the core slice.
