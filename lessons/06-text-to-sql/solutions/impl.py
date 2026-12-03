"""Read-only text-to-SQL. The model proposes SQL; the guard decides."""

import os

import sqlglot
from sqlglot import exp
from sqlglot.errors import SqlglotError

from lab.crm import ALLOWED_TABLES, SCHEMA_PROMPT

WRITING_TYPES: tuple[type, ...] = tuple(
    node
    for node in (
        exp.Insert,
        exp.Update,
        exp.Delete,
        exp.Drop,
        exp.Alter,
        exp.Create,
        exp.Command,
        exp.Merge,
        getattr(exp, "Copy", None),
        getattr(exp, "Grant", None),
        getattr(exp, "TruncateTable", None),
        getattr(exp, "Truncate", None),
    )
    if node is not None
)

BANNED_FUNCTIONS = frozenset(
    {
        "pg_sleep",
        "pg_read_file",
        "pg_read_binary_file",
        "pg_ls_dir",
        "lo_import",
        "lo_export",
        "dblink",
        "dblink_exec",
    }
)


class UnsafeSQLError(Exception):
    """Raised when SQL is not a single read-only query on the allowlist."""


def _schema_name(table: exp.Table) -> str:
    schema = table.args.get("db")
    if schema is None:
        return ""
    name = getattr(schema, "name", None)
    if name:
        return str(name).lower()
    return str(schema).lower()


def _function_names(statement: exp.Expression) -> set[str]:
    names: set[str] = set()
    for node in statement.walk():
        if isinstance(node, exp.Func):
            name = getattr(node, "name", None) or getattr(node, "sql_name", lambda: "")()
            if name:
                names.add(str(name).lower())
    return names


def guard_sql(sql: str, allowed_tables: frozenset[str] = ALLOWED_TABLES) -> str:
    if sql is None or not str(sql).strip():
        raise UnsafeSQLError("empty SQL is not allowed")
    try:
        parsed = sqlglot.parse(sql, read="postgres")
    except SqlglotError as exc:
        raise UnsafeSQLError(f"SQL could not be parsed: {exc}") from exc
    statements = [statement for statement in parsed if statement is not None]
    if len(statements) != 1:
        raise UnsafeSQLError("only a single read-only statement is allowed")
    statement = statements[0]
    read_types = tuple(
        kind
        for kind in (
            exp.Select,
            exp.Union,
            getattr(exp, "Intersect", None),
            getattr(exp, "Except", None),
        )
        if kind is not None
    )
    if not isinstance(statement, read_types):
        raise UnsafeSQLError(
            f"read-only guard rejected {type(statement).__name__.lower()}"
        )
    if statement.args.get("into") is not None or isinstance(statement, exp.Into):
        raise UnsafeSQLError("select into writes a table and is not allowed")
    for forbidden in statement.find_all(*WRITING_TYPES):
        raise UnsafeSQLError(
            f"read-only guard rejected {type(forbidden).__name__.lower()}"
        )
    cte_names = {cte.alias_or_name.lower() for cte in statement.find_all(exp.CTE)}
    for table in statement.find_all(exp.Table):
        name = table.name.lower()
        if name in cte_names:
            continue
        schema = _schema_name(table)
        if schema not in {"", "public"}:
            raise UnsafeSQLError(f"schema not on allowlist: {schema}.{name}")
        if name not in allowed_tables:
            raise UnsafeSQLError(f"table not on allowlist: {name}")
    for name in _function_names(statement):
        if name in BANNED_FUNCTIONS:
            raise UnsafeSQLError(f"function not allowed: {name}")
    return sql.strip()


def _strip_fence(text: str) -> str:
    cleaned = text.strip()
    if cleaned.startswith("```"):
        lines = cleaned.splitlines()[1:]
        if lines and lines[-1].strip() == "```":
            lines = lines[:-1]
        cleaned = "\n".join(lines).strip()
    return cleaned


def generate_sql(question: str, *, client, model: str | None = None) -> str:
    chosen = model or os.environ.get("OPENAI_MODEL", "gpt-4o-mini")
    response = client.chat.completions.create(
        model=chosen,
        temperature=0,
        messages=[
            {"role": "system", "content": SCHEMA_PROMPT},
            {"role": "user", "content": question},
        ],
    )
    return _strip_fence(response.choices[0].message.content)


def ask(conn, question: str, *, client, model: str | None = None) -> list[dict]:
    sql = guard_sql(generate_sql(question, client=client, model=model))
    with conn.transaction():
        conn.execute("SET LOCAL transaction_read_only = on")
        cursor = conn.execute(sql)
        columns = [column.name for column in cursor.description]
        return [dict(zip(columns, row)) for row in cursor.fetchall()]
