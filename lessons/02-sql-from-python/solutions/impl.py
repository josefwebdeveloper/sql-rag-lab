"""Reference psycopg helpers for lesson 2."""

from pathlib import Path

import psycopg

from lab.sql import split_sql


def connect(dsn: str) -> psycopg.Connection:
    return psycopg.connect(dsn)


def fetch_customer_by_email(conn, email: str) -> dict | None:
    row = conn.execute(
        """
        SELECT id, name, email, company
        FROM customers
        WHERE email = %s
        """,
        (email,),
    ).fetchone()
    if row is None:
        return None
    customer_id, name, found_email, company = row
    return {
        "id": customer_id,
        "name": name,
        "email": found_email,
        "company": company,
    }


def insert_note(conn, customer_id: int, body: str, deal_id: int | None = None) -> int:
    row = conn.execute(
        """
        INSERT INTO notes (customer_id, deal_id, body)
        VALUES (%s, %s, %s)
        RETURNING id
        """,
        (customer_id, deal_id, body),
    ).fetchone()
    return int(row[0])


def reassign_deal(conn, deal_id: int, new_customer_id: int, note_body: str) -> None:
    with conn.transaction():
        updated = conn.execute(
            """
            UPDATE deals
            SET customer_id = %s
            WHERE id = %s
            """,
            (new_customer_id, deal_id),
        )
        if updated.rowcount != 1:
            raise ValueError(f"deal {deal_id} not found")
        conn.execute(
            """
            INSERT INTO notes (customer_id, deal_id, body)
            VALUES (%s, %s, %s)
            """,
            (new_customer_id, deal_id, note_body),
        )


def apply_migrations(conn, directory: str | Path) -> list[str]:
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS schema_migrations (
            filename text PRIMARY KEY,
            applied_at timestamptz NOT NULL DEFAULT now()
        )
        """
    )
    applied: list[str] = []
    for path in sorted(Path(directory).glob("*.sql")):
        already = conn.execute(
            "SELECT 1 FROM schema_migrations WHERE filename = %s",
            (path.name,),
        ).fetchone()
        if already is not None:
            continue
        for statement in split_sql(path.read_text(encoding="utf-8")):
            conn.execute(statement)
        conn.execute(
            "INSERT INTO schema_migrations (filename) VALUES (%s)",
            (path.name,),
        )
        applied.append(path.name)
    return applied
