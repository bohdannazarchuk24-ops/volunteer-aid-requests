import pytest
from src.app import submit_aid_request, transition_aid_request
from src.db import get_connection, init_db
from src.domain import DomainError


def seed_basic_data(conn):
    req_id = conn.execute(
        "INSERT INTO requesters (name, phone, city) VALUES ('Olena', '+380500000001', 'Ivano-Frankivsk')"
    ).lastrowid
    vol1 = conn.execute(
        "INSERT INTO volunteers (name, phone, city) VALUES ('Max', '+380500000002', 'Ivano-Frankivsk')"
    ).lastrowid
    vol2 = conn.execute(
        "INSERT INTO volunteers (name, phone, city) VALUES ('Ira', '+380500000003', 'Ivano-Frankivsk')"
    ).lastrowid
    cat_food = conn.execute(
        "INSERT INTO aid_categories (name, description) VALUES ('Food', 'Food supplies')"
    ).lastrowid
    conn.commit()
    return req_id, vol1, vol2, cat_food


def test_submit_creates_open_request_and_outbox():
    conn = get_connection()
    init_db(conn)
    req_id, _, _, cat_food = seed_basic_data(conn)

    res = submit_aid_request(
        conn,
        requester_id=req_id,
        category_ids=[cat_food],
        description="Warm meals",
        urgency="high",
        location="Center",
    )

    assert res["status"] == "Open"
    outbox_count = conn.execute("SELECT COUNT(*) AS cnt FROM outbox").fetchone()["cnt"]
    assert outbox_count == 1


def test_br2_blocks_fourth_active_request():
    conn = get_connection()
    init_db(conn)
    req_id, _, _, cat_food = seed_basic_data(conn)

    for i in range(3):
        submit_aid_request(
            conn,
            requester_id=req_id,
            category_ids=[cat_food],
            description=f"Req {i}",
            urgency="normal",
            location="City",
        )

    with pytest.raises(DomainError) as exc:
        submit_aid_request(
            conn,
            requester_id=req_id,
            category_ids=[cat_food],
            description="Req 4",
            urgency="normal",
            location="City",
        )
    assert exc.value.code == 409


def test_claim_release_and_double_claim_conflict():
    conn = get_connection()
    init_db(conn)
    req_id, vol1, vol2, cat_food = seed_basic_data(conn)

    req = submit_aid_request(
        conn,
        requester_id=req_id,
        category_ids=[cat_food],
        description="Batteries",
        urgency="high",
        location="North",
    )

    assert transition_aid_request(
        conn, request_id=req["id"], event="claim", volunteer_id=vol1, fulfillment_type="Full"
    ) == "Claimed"

    with pytest.raises(DomainError) as exc:
        transition_aid_request(
            conn, request_id=req["id"], event="claim", volunteer_id=vol2, fulfillment_type="Full"
        )
    assert exc.value.code == 409

    assert transition_aid_request(conn, request_id=req["id"], event="release") == "Open"
    assert transition_aid_request(
        conn, request_id=req["id"], event="claim", volunteer_id=vol2, fulfillment_type="Partial"
    ) == "Claimed"
