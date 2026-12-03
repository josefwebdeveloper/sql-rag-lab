"""Lesson 2 checks."""

from pathlib import Path

import psycopg
import pytest

from lab.db import apply_sql_file

MIGRATIONS = Path(__file__).parent / "migrations"


def test_connect_selects_one(postgres_dsn, impl):
    conn = impl.connect(postgres_dsn)
    try:
        assert conn.execute("SELECT 1").fetchone()[0] == 1
    finally:
        conn.close()


def test_fetch_customer_is_parameterized(db, impl):
    apply_sql_file(db, "lessons/02-sql-from-python/migrations/001_crm.sql")
    apply_sql_file(db, "sql/seed.sql")
    found = impl.fetch_customer_by_email(db, "ada@analytical.example")
    assert found["name"] == "Ada Lovelace"
    assert found["company"] == "Analytical Engines"
    injected = "ada@analytical.example' OR '1'='1"
    assert impl.fetch_customer_by_email(db, injected) is None


def test_insert_note_stays_uncommitted(db, impl, postgres_dsn):
    apply_sql_file(db, "lessons/02-sql-from-python/migrations/001_crm.sql")
    apply_sql_file(db, "sql/seed.sql")
    body = "visible only inside this transaction"
    note_id = impl.insert_note(db, 1, body, 1)
    assert isinstance(note_id, int)
    row = db.execute("SELECT customer_id, deal_id, body FROM notes WHERE id = %s", (note_id,)).fetchone()
    assert row == (1, 1, body)
    try:
        with psycopg.connect(postgres_dsn) as other:
            other.execute("SET search_path TO lab, public")
            count = other.execute(
                "SELECT count(*) FROM notes WHERE body = %s",
                (body,),
            ).fetchone()[0]
    except psycopg.Error:
        count = 0
    assert count == 0, "TODO(02-sql-from-python): insert_note must not commit"


def test_reassign_deal_writes_both_rows(db, impl):
    apply_sql_file(db, "lessons/02-sql-from-python/migrations/001_crm.sql")
    apply_sql_file(db, "sql/seed.sql")
    impl.reassign_deal(db, 1, 2, "Moved the compiler pilot to Grace")
    owner = db.execute("SELECT customer_id FROM deals WHERE id = 1").fetchone()[0]
    assert owner == 2
    note = db.execute(
        "SELECT customer_id, deal_id FROM notes WHERE body = %s",
        ("Moved the compiler pilot to Grace",),
    ).fetchone()
    assert note == (2, 1)


def test_reassign_deal_rolls_back_when_customer_is_missing(db, impl):
    apply_sql_file(db, "lessons/02-sql-from-python/migrations/001_crm.sql")
    apply_sql_file(db, "sql/seed.sql")
    with pytest.raises(psycopg.Error):
        impl.reassign_deal(db, 1, 99999, "should not stick")
    owner = db.execute("SELECT customer_id FROM deals WHERE id = 1").fetchone()[0]
    assert owner == 1, "TODO(02-sql-from-python): reassign_deal must roll back the update"
    stuck = db.execute(
        "SELECT count(*) FROM notes WHERE body = %s",
        ("should not stick",),
    ).fetchone()[0]
    assert stuck == 0


def test_migrations_are_ordered_and_idempotent(db, impl):
    applied = impl.apply_migrations(db, MIGRATIONS)
    assert applied == ["001_crm.sql", "002_deal_owner.sql"]
    column = db.execute(
        """
        SELECT 1
        FROM information_schema.columns
        WHERE table_schema = current_schema()
          AND table_name = 'deals'
          AND column_name = 'owner_email'
        """
    ).fetchone()
    assert column is not None, "TODO(02-sql-from-python): 002_deal_owner.sql did not apply"
    assert impl.apply_migrations(db, MIGRATIONS) == []
