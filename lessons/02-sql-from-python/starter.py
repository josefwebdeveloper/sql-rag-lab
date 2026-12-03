"""Lesson 2 starter. The caller owns the transaction: do not commit or close ``conn``."""

from pathlib import Path


def connect(dsn: str):
    """TODO(02-sql-from-python): open a psycopg connection to ``dsn``."""
    raise NotImplementedError("TODO(02-sql-from-python): implement connect")


def fetch_customer_by_email(conn, email: str) -> dict | None:
    """TODO(02-sql-from-python): one customer or None.

    Keys: id, name, email, company. Parameterized equality on email.
    """
    raise NotImplementedError("TODO(02-sql-from-python): implement fetch_customer_by_email")


def insert_note(conn, customer_id: int, body: str, deal_id: int | None = None) -> int:
    """TODO(02-sql-from-python): insert a note and return its id. Do not commit."""
    raise NotImplementedError("TODO(02-sql-from-python): implement insert_note")


def reassign_deal(conn, deal_id: int, new_customer_id: int, note_body: str) -> None:
    """TODO(02-sql-from-python): move a deal and record a note in one transaction.

    Update deals.customer_id, then insert a note for the new customer and this deal.
    If the customer does not exist, roll the update back too. Use ``conn.transaction()``
    so a nested savepoint works when the caller already opened a transaction.
    Do not commit.
    """
    raise NotImplementedError("TODO(02-sql-from-python): implement reassign_deal")


def apply_migrations(conn, directory: str | Path) -> list[str]:
    """TODO(02-sql-from-python): apply pending ``*.sql`` files in sorted order.

    Record applied filenames in ``schema_migrations(filename text primary key,
    applied_at timestamptz not null default now())``. Return the names applied
    on this call. A second call returns an empty list. Use ``lab.sql.split_sql``
    because psycopg executes one statement at a time. Do not commit.
    """
    raise NotImplementedError("TODO(02-sql-from-python): implement apply_migrations")
