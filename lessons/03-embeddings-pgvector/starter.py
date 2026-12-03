"""Lesson 3 starter. ``embedder`` is ``Callable[[list[str]], list[list[float]]]``."""


def chunk_fixed(text: str, size: int, overlap: int) -> list[str]:
    """TODO(03-embeddings-pgvector): sliding windows.

    ``step = size - overlap``. Raise ValueError if size <= 0 or overlap is
    outside ``0 <= overlap < size``. Empty text returns []. The last window
    may be shorter. Do not emit an extra tail that is already inside the
    previous window.
    """
    raise NotImplementedError("TODO(03-embeddings-pgvector): implement chunk_fixed")


def chunk_paragraphs(text: str, max_chars: int) -> list[str]:
    """TODO(03-embeddings-pgvector): split on blank lines, then pack.

    Strip each paragraph. Merge neighbors with ``\\n\\n`` while the result
    fits in max_chars. A paragraph longer than max_chars is split with
    chunk_fixed(paragraph, max_chars, 0). Raise ValueError if max_chars <= 0.
    """
    raise NotImplementedError("TODO(03-embeddings-pgvector): implement chunk_paragraphs")


def ensure_schema(conn, dim: int) -> None:
    """TODO(03-embeddings-pgvector): documents + chunks with ``vector(dim)``.

    documents(id, source unique, body)
    chunks(id, document_id FK, strategy, ordinal, content, embedding vector(dim))
    Create the vector extension if needed and register pgvector on ``conn``.
    """
    raise NotImplementedError("TODO(03-embeddings-pgvector): implement ensure_schema")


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
    """TODO(03-embeddings-pgvector): store one document and its chunks.

    strategy is ``fixed`` or ``paragraph``. Re-ingest replaces chunks for that
    source and strategy. Return the number of chunks stored. Call embedder
    once with the chunk texts (skip the call when there are no chunks).
    """
    raise NotImplementedError("TODO(03-embeddings-pgvector): implement ingest_text")


def search_cosine(conn, query: str, embedder, *, strategy: str, limit: int = 5) -> list[dict]:
    """TODO(03-embeddings-pgvector): nearest chunks for one strategy.

    Embed ``query`` and order by pgvector cosine distance (``<=>``).
    Each hit is ``{"source", "content", "distance"}``. Distance is a float.
    Pass vectors to SQL as ``pgvector.Vector``. A bare list is a ``float8[]``
    and the ``<=>`` operator will not accept it.
    """
    raise NotImplementedError("TODO(03-embeddings-pgvector): implement search_cosine")
