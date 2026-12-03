"""Pytest hooks: --solutions, and an isolated Postgres schema per test."""

from pathlib import Path

import psycopg
import pytest

from lab.db import ensure_test_database, postgres_reachable, prepare_lesson_schema, reset_lesson_schema, test_dsn
from lab.loader import load_lesson_module, solutions_enabled


def pytest_addoption(parser: pytest.Parser) -> None:
    parser.addoption(
        "--solutions",
        action="store_true",
        default=False,
        help="Run lesson tests against solutions/impl.py instead of starter.py",
    )


@pytest.fixture(scope="session")
def postgres_dsn() -> str:
    if not postgres_reachable():
        pytest.skip(
            "Postgres is not reachable. Start it with: docker compose up -d --wait "
            "(or set DATABASE_URL). Database tests are skipped."
        )
    ensure_test_database()
    return test_dsn()


@pytest.fixture
def db(postgres_dsn: str):
    """Connection to an empty ``lab`` schema. Rolled back when the test ends."""
    reset_lesson_schema(postgres_dsn)
    conn = psycopg.connect(postgres_dsn)
    try:
        prepare_lesson_schema(conn)
        yield conn
    finally:
        conn.rollback()
        conn.close()


@pytest.fixture
def impl(request: pytest.FixtureRequest, pytestconfig: pytest.Config):
    lesson_dir = Path(str(request.node.fspath)).parent
    use_solutions = solutions_enabled(pytestconfig)
    suffix = "solution" if use_solutions else "starter"
    module_name = "sql_rag_" + lesson_dir.name.replace("-", "_") + "_" + suffix
    return load_lesson_module(lesson_dir, use_solutions, module_name)
