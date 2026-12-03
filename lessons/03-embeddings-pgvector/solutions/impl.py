"""Reference chunking, ingest, and cosine search."""

import re

from pgvector import Vector
from pgvector.psycopg import register_vector


def chunk_fixed(text: str, size: int, overlap: int) -> list[str]:
    if size <= 0:
        raise ValueError("size must be positive")
    if overlap < 0 or overlap >= size:
        raise ValueError("overlap must be >= 0 and < size")
    if text == "":
        return []
    step = size - overlap
    chunks: list[str] = []
    start = 0
    while start < len(text):
        chunks.append(text[start : start + size])
        if start + size >= len(text):
            break
        start += step
    return chunks


def chunk_paragraphs(text: str, max_chars: int) -> list[str]:
    if max_chars <= 0:
        raise ValueError("max_chars must be positive")
    paragraphs = [part.strip() for part in re.split(r"\n\s*\n", text) if part.strip()]
    chunks: list[str] = []
    current = ""
    for paragraph in paragraphs:
        if len(paragraph) > max_chars:
            if current:
                chunks.append(current)
                current = ""
            chunks.extend(chunk_fixed(paragraph, max_chars, 0))
            continue
        if not current:
            current = paragraph
            continue
        merged = f"{current}\n\n{paragraph}"
        if len(merged) <= max_chars:
            current = merged
        else:
            chunks.append(current)
            current = paragraph
    if current:
        chunks.append(current)
    return chunks


def ensure_schema(conn, dim: int) -> None:
    if dim <= 0:
        raise ValueError("dim must be positive")
    register_vector(conn)
    conn.execute("CREATE EXTENSION IF NOT EXISTS vector")
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS documents (
            id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
            source text NOT NULL UNIQUE,
            body text NOT NULL
        )
        """
    )
    conn.execute(
        f"""
        CREATE TABLE IF NOT EXISTS chunks (
            id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
            document_id bigint NOT NULL REFERENCES documents (id) ON DELETE CASCADE,
            strategy text NOT NULL,
            ordinal integer NOT NULL,
            content text NOT NULL,
            embedding vector({int(dim)}) NOT NULL
        )
        """
    )


def _chunks_for(text: str, strategy: str, size: int, overlap: int, max_chars: int) -> list[str]:
    if strategy == "fixed":
        return chunk_fixed(text, size, overlap)
    if strategy == "paragraph":
        return chunk_paragraphs(text, max_chars)
    raise ValueError(f"unknown strategy: {strategy}")


def ingest_text(
    conn,
    source: str,
    text: str,
    strategy: str,
    embedder,
    *,
    size: int = 400,
    overlap: int = 40,
    max_chars: int = 400,
) -> int:
    chunks = _chunks_for(text, strategy, size, overlap, max_chars)
    vectors = embedder(chunks) if chunks else []
    if len(vectors) != len(chunks):
        raise ValueError("embedder returned the wrong number of vectors")
    existing = conn.execute(
        "SELECT id FROM documents WHERE source = %s",
        (source,),
    ).fetchone()
    if existing is None:
        document_id = conn.execute(
            "INSERT INTO documents (source, body) VALUES (%s, %s) RETURNING id",
            (source, text),
        ).fetchone()[0]
    else:
        document_id = existing[0]
        conn.execute(
            "UPDATE documents SET body = %s WHERE id = %s",
            (text, document_id),
        )
    conn.execute(
        "DELETE FROM chunks WHERE document_id = %s AND strategy = %s",
        (document_id, strategy),
    )
    for ordinal, (content, vector) in enumerate(zip(chunks, vectors)):
        conn.execute(
            """
            INSERT INTO chunks (document_id, strategy, ordinal, content, embedding)
            VALUES (%s, %s, %s, %s, %s)
            """,
            (document_id, strategy, ordinal, content, Vector(vector)),
        )
    return len(chunks)


def search_cosine(conn, query: str, embedder, *, strategy: str, limit: int = 5) -> list[dict]:
    vector = Vector(embedder([query])[0])
    rows = conn.execute(
        """
        SELECT d.source, c.content, (c.embedding <=> %s) AS distance
        FROM chunks AS c
        JOIN documents AS d ON d.id = c.document_id
        WHERE c.strategy = %s
        ORDER BY c.embedding <=> %s, c.id
        LIMIT %s
        """,
        (vector, strategy, vector, limit),
    ).fetchall()
    return [
        {"source": source, "content": content, "distance": float(distance)}
        for source, content, distance in rows
    ]
