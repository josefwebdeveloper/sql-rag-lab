"""Lesson 6 starter. The guard is the assignment. The schema prompt is given."""

from lab.crm import ALLOWED_TABLES, SCHEMA_PROMPT

__all__ = ["ALLOWED_TABLES", "SCHEMA_PROMPT", "UnsafeSQLError", "ask", "generate_sql", "guard_sql"]


class UnsafeSQLError(Exception):
    """Raised when SQL is not a single read-only query on the allowlist."""


def guard_sql(sql: str, allowed_tables: frozenset[str] = ALLOWED_TABLES) -> str:
    """TODO(06-text-to-sql): accept one read-only statement or raise UnsafeSQLError.

    Reject writes (INSERT, UPDATE, DELETE, DROP, ALTER, TRUNCATE, SELECT INTO,
    data-modifying CTEs), more than one statement, tables outside
    ``allowed_tables``, non-public schemas, and file/network functions such as
    pg_read_file, pg_sleep, lo_import, and dblink.
    Return the stripped SQL when it is safe.
    """
    raise NotImplementedError("TODO(06-text-to-sql): implement guard_sql")


def generate_sql(question: str, *, client, model: str | None = None) -> str:
    """TODO(06-text-to-sql): ask the client for one SELECT, using SCHEMA_PROMPT.

    Strip a markdown fence if the model adds one. Do not execute the SQL.
    Model defaults to ``OPENAI_MODEL`` or ``gpt-4o-mini``.
    """
    raise NotImplementedError("TODO(06-text-to-sql): implement generate_sql")


def ask(conn, question: str, *, client, model: str | None = None) -> list[dict]:
    """TODO(06-text-to-sql): generate SQL, run it through guard_sql, then execute.

    Set the transaction read-only (``SET LOCAL transaction_read_only = on``)
    inside ``conn.transaction()`` so a nested savepoint stays on the caller's
    transaction. Return a list of dicts keyed by column name. Do not commit.
    """
    raise NotImplementedError("TODO(06-text-to-sql): implement ask")
