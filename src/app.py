from datetime import datetime, timezone
import sqlite3
from src.domain import ACTIVE_STATUSES, DomainError, MAX_ACTIVE_REQUESTS, next_state


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def submit_aid_request(
    conn: sqlite3.Connection,
    *,
    requester_id: int,
    category_ids: list[int],
    description: str,
    urgency: str,
    location: str,
) -> dict:
    if not category_ids or not description.strip() or not urgency.strip() or not location.strip():
        raise DomainError(400, "Missing or invalid required fields.")

    unique_categories = list(dict.fromkeys(category_ids))

    with conn:
        requester = conn.execute(
            "SELECT id, phone FROM requesters WHERE id = ?", (requester_id,)
        ).fetchone()
        if requester is None:
            raise DomainError(400, "Requester does not exist.")

        placeholders = ",".join("?" for _ in unique_categories)
        found_categories = conn.execute(
            f"SELECT id FROM aid_categories WHERE id IN ({placeholders})",
            unique_categories,
        ).fetchall()
        if len(found_categories) != len(unique_categories):
            raise DomainError(400, "One or more aid categories do not exist.")

        active_count = conn.execute(
            """
            SELECT COUNT(*) AS cnt
            FROM aid_requests
            WHERE requester_id = ? AND status IN ('Open', 'Claimed', 'InProgress')
            """,
            (requester_id,),
        ).fetchone()["cnt"]

        if active_count >= MAX_ACTIVE_REQUESTS:
            raise DomainError(409, "Requester already has 3 active aid requests.")

        created_at = _now_iso()
        cur = conn.execute(
            """
            INSERT INTO aid_requests (
                requester_id, volunteer_id, description, urgency, location,
                created_at, status, fulfillment_type, fulfillment_note
            )
            VALUES (?, NULL, ?, ?, ?, ?, 'Open', NULL, NULL)
            """,
            (requester_id, description.strip(), urgency.strip(), location.strip(), created_at),
        )
        request_id = cur.lastrowid

        for cat_id in unique_categories:
            conn.execute(
                "INSERT INTO aid_request_categories (aid_request_id, aid_category_id) VALUES (?, ?)",
                (request_id, cat_id),
            )

        conn.execute(
            "INSERT INTO outbox (recipient, message, created_at, sent_at) VALUES (?, ?, ?, NULL)",
            (
                requester["phone"],
                f"AidRequest #{request_id} created with status Open.",
                created_at,
            ),
        )

    return {
        "id": request_id,
        "status": "Open",
        "categories": unique_categories,
    }


def transition_aid_request(
    conn: sqlite3.Connection,
    *,
    request_id: int,
    event: str,
    volunteer_id: int | None = None,
    fulfillment_type: str | None = None,
    fulfillment_note: str | None = None,
) -> str:
    with conn:
        row = conn.execute(
            """
            SELECT r.id, r.status, r.volunteer_id, req.phone AS requester_phone
            FROM aid_requests r
            JOIN requesters req ON req.id = r.requester_id
            WHERE r.id = ?
            """,
            (request_id,),
        ).fetchone()
        if row is None:
            raise DomainError(404, "Aid request not found.")

        if event == "claim":
            if volunteer_id is None or not fulfillment_type:
                raise DomainError(400, "Volunteer and fulfillment_type are required to claim.")
            if row["status"] != "Open" or row["volunteer_id"] is not None:
                raise DomainError(409, "Aid request is already claimed or not Open.")

        target_status = next_state(row["status"], event)

        new_volunteer_id = row["volunteer_id"]
        new_fulfillment_type = fulfillment_type
        new_fulfillment_note = fulfillment_note

        if event == "claim":
            new_volunteer_id = volunteer_id
        elif event == "release":
            new_volunteer_id = None
            new_fulfillment_type = None
            new_fulfillment_note = None

        conn.execute(
            """
            UPDATE aid_requests
            SET status = ?, volunteer_id = ?, fulfillment_type = ?, fulfillment_note = ?
            WHERE id = ?
            """,
            (target_status, new_volunteer_id, new_fulfillment_type, new_fulfillment_note, request_id),
        )

        conn.execute(
            "INSERT INTO outbox (recipient, message, created_at, sent_at) VALUES (?, ?, ?, NULL)",
            (
                row["requester_phone"],
                f"AidRequest #{request_id} transitioned via '{event}' to {target_status}.",
                _now_iso(),
            ),
        )

    return target_status
