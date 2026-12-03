"""Hybrid search and a cited answer. The LLM client is injectable."""

import os

from openai import OpenAI
from pgvector import Vector
from pgvector.psycopg import register_vector

RRF_K = 60
CANDIDATE_MULTIPLIER = 3


def ensure_rag_schema(conn, dim: int) -> None:
    if dim <= 0:
        raise ValueError("dim must be positive")
    register_vector(conn)
    conn.execute("CREATE EXTENSION IF NOT EXISTS vector")
    conn.execute(
        f"""
        CREATE TABLE IF NOT EXISTS rag_chunks (
            id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
            source text NOT NULL,
            content text NOT NULL,
            embedding vector({int(dim)}) NOT NULL,
            tsv tsvector GENERATED ALWAYS AS (to_tsvector('english', content)) STORED
        )
        """
    )
    conn.execute(
        """
        CREATE INDEX IF NOT EXISTS rag_chunks_tsv_idx
        ON rag_chunks USING gin (tsv)
        """
    )


def index_passages(conn, passages: list[dict], embedder) -> int:
    if not passages:
        return 0
    vectors = embedder([passage["content"] for passage in passages])
    if len(vectors) != len(passages):
        raise ValueError("embedder returned the wrong number of vectors")
    for passage, vector in zip(passages, vectors):
        conn.execute(
            """
            INSERT INTO rag_chunks (source, content, embedding)
            VALUES (%s, %s, %s)
            """,
            (passage["source"], passage["content"], Vector(vector)),
        )
    return len(passages)


def _rrf(rankings: list[list[int]]) -> list[tuple[int, float]]:
    scores: dict[int, float] = {}
    for ranking in rankings:
        for rank, chunk_id in enumerate(ranking, start=1):
            scores[chunk_id] = scores.get(chunk_id, 0.0) + 1.0 / (RRF_K + rank)
    return sorted(scores.items(), key=lambda item: (-item[1], item[0]))


def hybrid_search(conn, query: str, embedder, *, limit: int = 5, reranker=None) -> list[dict]:
    vector = Vector(embedder([query])[0])
    pool = max(limit, 1) * CANDIDATE_MULTIPLIER
    vector_rows = conn.execute(
        """
        SELECT id, source, content
        FROM rag_chunks
        ORDER BY embedding <=> %s, id
        LIMIT %s
        """,
        (vector, pool),
    ).fetchall()
    fts_rows = conn.execute(
        """
        SELECT id, source, content
        FROM rag_chunks
        WHERE tsv @@ plainto_tsquery('english', %s)
        ORDER BY ts_rank(tsv, plainto_tsquery('english', %s)) DESC, id
        LIMIT %s
        """,
        (query, query, pool),
    ).fetchall()
    by_id: dict[int, tuple] = {}
    for row in vector_rows + fts_rows:
        by_id[row[0]] = row
    fused = _rrf([[row[0] for row in vector_rows], [row[0] for row in fts_rows]])
    hits = []
    for chunk_id, score in fused:
        _, source, content = by_id[chunk_id]
        hits.append(
            {
                "id": chunk_id,
                "source": source,
                "content": content,
                "score": score,
            }
        )
    if reranker is not None:
        hits = list(reranker(query, hits))
    return hits[:limit]


def _default_model(model: str | None) -> str:
    return model or os.environ.get("OPENAI_MODEL", "gpt-4o-mini")


def answer_question(
    query: str,
    passages: list[dict],
    *,
    client=None,
    model: str | None = None,
) -> dict:
    chosen = _default_model(model)
    if client is None:
        client = OpenAI()
    blocks = [f"[{passage['source']}]\n{passage['content']}" for passage in passages]
    user = f"Question: {query}\n\nPassages:\n\n" + "\n\n".join(blocks)
    response = client.chat.completions.create(
        model=chosen,
        temperature=0,
        messages=[
            {
                "role": "system",
                "content": (
                    "Answer using only the passages. Cite sources in square "
                    "brackets, for example [note:1]. If the passages do not "
                    "contain the answer, say you do not know."
                ),
            },
            {"role": "user", "content": user},
        ],
    )
    citations = [
        {"source": passage["source"], "snippet": passage["content"][:240]}
        for passage in passages
    ]
    return {
        "text": response.choices[0].message.content,
        "citations": citations,
        "model": chosen,
    }
