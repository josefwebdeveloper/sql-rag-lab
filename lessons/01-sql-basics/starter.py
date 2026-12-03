"""Lesson 1 starter. Replace each NotImplementedError.

Return ``(sql, params)`` for queries. Use ``%s`` placeholders, never f-strings.
Column order is part of the contract. See the docstrings.
"""


def customers_by_company(company: str) -> tuple[str, tuple]:
    """TODO(01-sql-basics): customers in ``company``.

    Columns: id, name, email. Filter with ``WHERE company = %s``. Order by id.
    """
    raise NotImplementedError("TODO(01-sql-basics): implement customers_by_company")


def deals_with_customer() -> tuple[str, tuple]:
    """TODO(01-sql-basics): every deal plus the customer name.

    Columns: deal id, title, amount, stage, customer name as customer_name.
    Join deals to customers. Order by deal id.
    """
    raise NotImplementedError("TODO(01-sql-basics): implement deals_with_customer")


def revenue_by_stage() -> tuple[str, tuple]:
    """TODO(01-sql-basics): one row per stage.

    Columns: stage, deal_count, revenue (SUM of amount). GROUP BY stage.
    Order by stage name.
    """
    raise NotImplementedError("TODO(01-sql-basics): implement revenue_by_stage")


def open_pipeline_by_customer() -> tuple[str, tuple]:
    """TODO(01-sql-basics): open pipeline (stage not won or lost) per customer.

    Columns: customer name, pipeline (SUM of amount).
    Order by pipeline descending, then name.
    """
    raise NotImplementedError("TODO(01-sql-basics): implement open_pipeline_by_customer")


def index_statements() -> list[str]:
    """TODO(01-sql-basics): CREATE INDEX statements.

    Required names:
    - deals_customer_id_idx on deals(customer_id)
    - notes_customer_id_idx on notes(customer_id)
    """
    raise NotImplementedError("TODO(01-sql-basics): implement index_statements")


def deals_for_customer(customer_id: int) -> tuple[str, tuple]:
    """TODO(01-sql-basics): deals for one customer, so an index can serve it.

    Columns: id, title, amount, stage. ``WHERE customer_id = %s``. Order by id.
    """
    raise NotImplementedError("TODO(01-sql-basics): implement deals_for_customer")
