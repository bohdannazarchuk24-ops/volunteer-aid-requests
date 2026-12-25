import sqlite3
from pathlib import Path

ALLOWED_STATUSES = (
    "Open",
    "Claimed",
    "InProgress",
    "Fulfilled",
    "Cancelled",
    "Expired",
)

ALLOWED_FULFILLMENT_TYPES = ("Full", "Partial")


def get_connection(db_path: str | Path = ":memory:") -> sqlite3.Connection:
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn


def init_db(conn: sqlite3.Connection) -> None:
    conn.executescript(
        """
        CREATE TABLE IF NOT EXISTS requesters (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            phone TEXT NOT NULL UNIQUE,
            city TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS volunteers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            phone TEXT NOT NULL UNIQUE,
            city TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS aid_categories (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL UNIQUE,
            description TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS aid_requests (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            requester_id INTEGER NOT NULL REFERENCES requesters(id),
            volunteer_id INTEGER REFERENCES volunteers(id),
            description TEXT NOT NULL,
            urgency TEXT NOT NULL,
            location TEXT NOT NULL,
            created_at TEXT NOT NULL,
            status TEXT NOT NULL CHECK (status IN (
                'Open', 'Claimed', 'InProgress', 'Fulfilled', 'Cancelled', 'Expired'
            )),
            fulfillment_type TEXT CHECK (fulfillment_type IN ('Full', 'Partial')),
            fulfillment_note TEXT
        );

        CREATE TABLE IF NOT EXISTS aid_request_categories (
            aid_request_id INTEGER NOT NULL REFERENCES aid_requests(id) ON DELETE CASCADE,
            aid_category_id INTEGER NOT NULL REFERENCES aid_categories(id),
            PRIMARY KEY (aid_request_id, aid_category_id)
        );

        CREATE TABLE IF NOT EXISTS outbox (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            recipient TEXT NOT NULL,
            message TEXT NOT NULL,
            created_at TEXT NOT NULL,
            sent_at TEXT
        );
        """
    )
    conn.commit()
