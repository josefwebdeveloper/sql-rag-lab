"""CRM facts shared by the text-to-SQL lesson. Not a solution."""

ALLOWED_TABLES = frozenset({"customers", "deals", "notes"})

SCHEMA_PROMPT = """You translate a question about a CRM into one Postgres SELECT.

Tables:
- customers(id, name, email, company, created_at)
- deals(id, customer_id, title, amount, stage, created_at)
  stage is one of: lead, qualified, proposal, won, lost
- notes(id, customer_id, deal_id, body, created_at)

Rules:
- Output SQL only. No markdown fences.
- One read-only SELECT (joins and CTEs are fine).
- Use only the tables above. Do not invent columns.
"""
