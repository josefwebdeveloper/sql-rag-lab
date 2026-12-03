"""Lesson 1 checks. Starters raise NotImplementedError until you fill them in."""

from decimal import Decimal

from lab.db import seed_crm


def _rows(db, query: tuple[str, tuple]):
    sql, params = query
    return db.execute(sql, params).fetchall()


def test_customers_by_company_filters_and_parameterizes(db, impl):
    seed_crm(db)
    sql, params = impl.customers_by_company("NASA Langley")
    assert "%s" in sql, "TODO(01-sql-basics): customers_by_company must use a %s placeholder"
    assert "NASA" not in sql
    rows = db.execute(sql, params).fetchall()
    assert rows == [(4, "Katherine Johnson", "katherine@nasa.example")]

    injected = "NASA Langley' OR '1'='1"
    sql, params = impl.customers_by_company(injected)
    assert db.execute(sql, params).fetchall() == []


def test_deals_with_customer_join(db, impl):
    seed_crm(db)
    rows = _rows(db, impl.deals_with_customer())
    assert len(rows) == 6
    assert rows[0] == (1, "Compiler pilot", Decimal("12000.00"), "qualified", "Ada Lovelace")
    assert rows[2][4] == "Grace Hopper"
    assert rows[5][1] == "Legacy support"


def test_revenue_by_stage(db, impl):
    seed_crm(db)
    rows = _rows(db, impl.revenue_by_stage())
    assert [row[0] for row in rows] == ["lead", "lost", "proposal", "qualified", "won"]
    by_stage = {stage: (count, revenue) for stage, count, revenue in rows}
    assert by_stage["lead"] == (1, Decimal("8000.00"))
    assert by_stage["lost"] == (1, Decimal("5000.00"))
    assert by_stage["proposal"] == (2, Decimal("75000.00"))
    assert by_stage["qualified"] == (1, Decimal("12000.00"))
    assert by_stage["won"] == (1, Decimal("30000.00"))


def test_open_pipeline_excludes_closed_deals(db, impl):
    seed_crm(db)
    rows = _rows(db, impl.open_pipeline_by_customer())
    assert rows == [
        ("Ada Lovelace", Decimal("60000.00")),
        ("Katherine Johnson", Decimal("27000.00")),
        ("Alan Turing", Decimal("8000.00")),
    ]


def test_indexes_and_explain(db, impl):
    seed_crm(db)
    for statement in impl.index_statements():
        db.execute(statement)
    names = {
        row[0]
        for row in db.execute(
            "SELECT indexname FROM pg_indexes WHERE schemaname = current_schema()"
        ).fetchall()
    }
    assert "deals_customer_id_idx" in names, "TODO(01-sql-basics): create deals_customer_id_idx"
    assert "notes_customer_id_idx" in names, "TODO(01-sql-basics): create notes_customer_id_idx"

    sql, params = impl.deals_for_customer(1)
    rows = db.execute(sql, params).fetchall()
    assert [row[0] for row in rows] == [1, 2]

    db.execute("SET enable_seqscan = off")
    plan_rows = db.execute(f"EXPLAIN {sql}", params).fetchall()
    plan = "\n".join(row[0] for row in plan_rows)
    assert "Index" in plan, (
        "TODO(01-sql-basics): deals_for_customer should filter deals.customer_id "
        f"so the planner can use deals_customer_id_idx.\n{plan}"
    )
