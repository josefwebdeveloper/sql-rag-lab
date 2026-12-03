"""Postgres connections for local Docker and for pytest."""

import os
from pathlib import Path
from urllib.parse import urlsplit, urlunsplit

import psycopg
from pgvector.psycopg import register_vector

from lab.sql import split_sql

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_DSN = "postgresql://sqlrag:sqlrag@localhost:5432/sql_rag_lab"
TEST_DB_NAME = "sql_rag_lab_test"


def app_dsn() -> str:
    return os.environ.get("DATABASE_URL", DEFAULT_DSN)


def test_dsn() -> str:
    override = os.environ.get("TEST_DATABASE_URL")
    if override:
        return override
    return with_database(app_dsn(), TEST_DB_NAME)


def with_database(dsn: str, database: str) -> str:
    parts = urlsplit(dsn)
    return urlunsplit((parts.scheme, parts.netloc, f"/{database}", parts.query, parts.fragment))


def postgres_reachable(dsn: str | None = None) -> bool:
    target = dsn or app_dsn()
    try:
        with psycopg.connect(target, connect_timeout=3) as conn:
            conn.execute("SELECT 1")
    except Exception:
        return False
    return True


def ensure_test_database() -> str:
    """Create the test database (unless TEST_DATABASE_URL is set) and pgvector."""
    target = test_dsn()
    if os.environ.get("TEST_DATABASE_URL") is None:
        with psycopg.connect(app_dsn(), autocommit=True) as conn:
            exists = conn.execute(
                "SELECT 1 FROM pg_database WHERE datname = %s",
                (TEST_DB_NAME,),
            ).fetchone()
            if exists is None:
                conn.execute(
                    psycopg.sql.SQL("CREATE DATABASE {}").format(
                        psycopg.sql.Identifier(TEST_DB_NAME)
                    )
                )
    with psycopg.connect(target, autocommit=True) as conn:
        conn.execute("CREATE EXTENSION IF NOT EXISTS vector")
    return target


def apply_sql_file(conn: psycopg.Connection, relative_path: str) -> None:
    script = (ROOT / relative_path).read_text(encoding="utf-8")
    for statement in split_sql(script):
        conn.execute(statement)


def seed_crm(conn: psycopg.Connection) -> None:
    apply_sql_file(conn, "sql/schema.sql")
    apply_sql_file(conn, "sql/seed.sql")


def prepare_lesson_schema(conn: psycopg.Connection) -> None:
    """Point the connection at an empty ``lab`` schema. Vector stays in public."""
    conn.execute("SET search_path TO lab, public")
    register_vector(conn)


def reset_lesson_schema(dsn: str) -> None:
    with psycopg.connect(dsn, autocommit=True) as conn:
        conn.execute("DROP SCHEMA IF EXISTS lab CASCADE")
        conn.execute("CREATE SCHEMA lab")
