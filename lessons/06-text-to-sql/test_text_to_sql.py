"""Lesson 6 checks. The model is fake. Writes never reach the database."""

import psycopg
import pytest

from lab.db import seed_crm
from lab.fakes import FakeClient


def _rejects(impl, sql: str, match: str) -> None:
    with pytest.raises((impl.UnsafeSQLError, psycopg.Error), match=match):
        impl.guard_sql(sql)


def test_guard_allows_a_join(impl):
    sql = impl.guard_sql(
        """
        SELECT c.name, d.title
        FROM customers AS c
        JOIN deals AS d ON d.customer_id = c.id
        WHERE d.stage = 'proposal'
        """
    )
    assert "customers" in sql.lower()


def test_guard_rejects_writes_and_stacked_statements(impl):
    _rejects(impl, "DELETE FROM notes", "delete")
    _rejects(impl, "UPDATE deals SET amount = 0", "update")
    _rejects(
        impl,
        "INSERT INTO customers (name, email, company) VALUES ('a', 'a@b.c', 'a')",
        "insert",
    )
    _rejects(impl, "DROP TABLE customers", "drop")
    _rejects(impl, "SELECT * INTO backup FROM customers", "into")
    _rejects(impl, "SELECT * FROM customers; DROP TABLE customers", "single")


def test_guard_rejects_unknown_tables_and_functions(impl):
    _rejects(impl, "SELECT * FROM secrets", "secrets")
    _rejects(impl, "SELECT * FROM pg_catalog.pg_tables", "pg_catalog")
    _rejects(
        impl,
        "SELECT id FROM customers UNION SELECT id FROM secrets",
        "secrets",
    )
    _rejects(impl, "SELECT pg_sleep(1)", "pg_sleep")
    _rejects(
        impl,
        "WITH removed AS (DELETE FROM notes RETURNING id) SELECT * FROM removed",
        "delete",
    )


def test_generate_sql_strips_a_fence(impl):
    client = FakeClient("```sql\nSELECT name FROM customers\n```")
    sql = impl.generate_sql("list names", client=client)
    assert "```" not in sql
    assert sql.upper().startswith("SELECT")
    assert client.calls[0]["temperature"] == 0


def test_ask_runs_a_guarded_select(db, impl):
    seed_crm(db)
    client = FakeClient(
        "SELECT name FROM customers WHERE email = 'ada@analytical.example'"
    )
    rows = impl.ask(db, "What is Ada's name?", client=client)
    assert rows == [{"name": "Ada Lovelace"}]


def test_ask_rejects_a_write_from_the_model(db, impl):
    seed_crm(db)
    before = db.execute("SELECT count(*) FROM notes").fetchone()[0]
    client = FakeClient("DELETE FROM notes")
    with pytest.raises((impl.UnsafeSQLError, psycopg.Error), match="delete"):
        impl.ask(db, "delete the notes", client=client)
    after = db.execute("SELECT count(*) FROM notes").fetchone()[0]
    assert after == before
    assert after == 20
