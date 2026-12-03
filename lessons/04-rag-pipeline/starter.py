"""Lesson 4 starter. Pass a chat client in tests. OpenAI is only the default."""

import os

from openai import OpenAI


def ensure_rag_schema(conn, dim: int) -> None:
    """TODO(04-rag-pipeline): table rag_chunks.

    Columns: id, source, content, embedding vector(dim),
    tsv tsvector generated from content (english) and stored.
    A GIN index on tsv is part of the schema.
    """
    raise NotImplementedError("TODO(04-rag-pipeline): implement ensure_rag_schema")


def index_passages(conn, passages: list[dict], embedder) -> int:
    """TODO(04-rag-pipeline): insert passages.

    Each passage has ``source`` and ``content``. Embed contents in one call.
    Return how many rows were inserted.
    """
    raise NotImplementedError("TODO(04-rag-pipeline): implement index_passages")


def hybrid_search(conn, query: str, embedder, *, limit: int = 5, reranker=None) -> list[dict]:
    """TODO(04-rag-pipeline): full-text plus vectors, fused with RRF.

    Take ``limit * 3`` hits from cosine distance and from
    ``ts_rank`` / ``plainto_tsquery('english', query)``. Fuse by chunk id with
    ``1 / (60 + rank)``. If ``reranker`` is given, call
    ``reranker(query, hits)`` before slicing to ``limit``.
    Each hit is ``{"id", "source", "content", "score"}``.
    Store and query embeddings as ``pgvector.Vector``, not a bare list.
    """
    raise NotImplementedError("TODO(04-rag-pipeline): implement hybrid_search")


def answer_question(query: str, passages: list[dict], *, client=None, model: str | None = None) -> dict:
    """TODO(04-rag-pipeline): answer from passages and return citations.

    Model defaults to the ``OPENAI_MODEL`` env var, then ``gpt-4o-mini``.
    When ``client`` is None, construct ``OpenAI()`` so the key comes from
    ``OPENAI_API_KEY`` in the environment. Tests always pass ``client``.
    Return ``{"text", "citations", "model"}`` where each citation is
    ``{"source", "snippet"}`` for every passage you were given, in order.
    The prompt must include each passage source and content.
    """
    raise NotImplementedError("TODO(04-rag-pipeline): implement answer_question")


def _default_model(model: str | None) -> str:
    return model or os.environ.get("OPENAI_MODEL", "gpt-4o-mini")


def _client_or_default(client):
    if client is None:
        return OpenAI()
    return client
