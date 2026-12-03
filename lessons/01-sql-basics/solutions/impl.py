"""Reference SQL for lesson 1. Loaded only with --solutions or SOLUTIONS=1."""


def customers_by_company(company: str) -> tuple[str, tuple]:
    sql = """
        SELECT id, name, email
        FROM customers
        WHERE company = %s
        ORDER BY id
    """
    return sql, (company,)


def deals_with_customer() -> tuple[str, tuple]:
    sql = """
        SELECT d.id, d.title, d.amount, d.stage, c.name AS customer_name
        FROM deals AS d
        JOIN customers AS c ON c.id = d.customer_id
        ORDER BY d.id
    """
    return sql, ()


def revenue_by_stage() -> tuple[str, tuple]:
    sql = """
        SELECT stage, COUNT(*) AS deal_count, SUM(amount) AS revenue
        FROM deals
        GROUP BY stage
        ORDER BY stage
    """
    return sql, ()


def open_pipeline_by_customer() -> tuple[str, tuple]:
    sql = """
        SELECT c.name, SUM(d.amount) AS pipeline
        FROM customers AS c
        JOIN deals AS d ON d.customer_id = c.id
        WHERE d.stage NOT IN ('won', 'lost')
        GROUP BY c.id, c.name
        ORDER BY pipeline DESC, c.name
    """
    return sql, ()


def index_statements() -> list[str]:
    return [
        "CREATE INDEX deals_customer_id_idx ON deals (customer_id)",
        "CREATE INDEX notes_customer_id_idx ON notes (customer_id)",
    ]


def deals_for_customer(customer_id: int) -> tuple[str, tuple]:
    sql = """
        SELECT id, title, amount, stage
        FROM deals
        WHERE customer_id = %s
        ORDER BY id
    """
    return sql, (customer_id,)
