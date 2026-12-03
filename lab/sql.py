"""Split lesson SQL scripts into single statements for psycopg."""


def split_sql(script: str) -> list[str]:
    """Split a script on semicolons.

    Lesson SQL has no functions or string literals that contain semicolons.
    Full-line ``--`` comments are kept with the statement they precede, except
    leading comments before the first statement.
    """
    statements: list[str] = []
    current: list[str] = []
    for line in script.splitlines():
        stripped = line.strip()
        if not current and (stripped == "" or stripped.startswith("--")):
            continue
        current.append(line)
        if stripped.endswith(";"):
            statement = "\n".join(current).strip().rstrip(";").strip()
            if statement:
                statements.append(statement)
            current = []
    tail = "\n".join(current).strip().rstrip(";").strip()
    if tail:
        statements.append(tail)
    return statements
