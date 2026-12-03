"""Lesson 3 checks. Embedders are local functions; nothing calls OpenAI."""

import pytest

from lab.fakes import hash_embedder


def test_chunk_fixed_windows_and_validation(impl):
    assert impl.chunk_fixed("", 4, 1) == []
    assert impl.chunk_fixed("abcdefghij", 4, 1) == ["abcd", "defg", "ghij"]
    assert impl.chunk_fixed("abcdefghij", 4, 0) == ["abcd", "efgh", "ij"]
    with pytest.raises(ValueError):
        impl.chunk_fixed("abc", 2, 2)
    with pytest.raises(ValueError):
        impl.chunk_fixed("abc", 0, 0)


def test_chunk_paragraphs_packs_and_splits(impl):
    text = "one\n\ntwo\n\nthree"
    assert impl.chunk_paragraphs(text, 8) == ["one\n\ntwo", "three"]
    assert impl.chunk_paragraphs(text, 100) == ["one\n\ntwo\n\nthree"]
    assert impl.chunk_paragraphs("abcdefghij", 4) == ["abcd", "efgh", "ij"]
    assert impl.chunk_paragraphs(" \n\n ", 10) == []
    with pytest.raises(ValueError):
        impl.chunk_paragraphs("abc", 0)


def test_ingest_and_cosine_search_hits_the_same_text(db, impl):
    embedder = hash_embedder(32)
    impl.ensure_schema(db, dim=32)
    stored = impl.ingest_text(
        db,
        "note:1",
        "alpha compilers unique",
        "fixed",
        embedder,
        size=500,
        overlap=20,
    )
    impl.ingest_text(
        db,
        "note:2",
        "beta budgets unique",
        "fixed",
        embedder,
        size=500,
        overlap=20,
    )
    assert stored == 1
    hits = impl.search_cosine(
        db,
        "alpha compilers unique",
        embedder,
        strategy="fixed",
        limit=2,
    )
    assert hits[0]["source"] == "note:1"
    assert hits[0]["distance"] == pytest.approx(0.0, abs=1e-5)
    assert hits[1]["source"] == "note:2"


def test_strategies_store_different_chunk_counts(db, impl):
    embedder = hash_embedder(8)
    impl.ensure_schema(db, dim=8)
    text = "para one is here.\n\npara two is here.\n\npara three is here."
    fixed_count = impl.ingest_text(
        db, "note:long", text, "fixed", embedder, size=10, overlap=0
    )
    paragraph_count = impl.ingest_text(
        db, "note:long", text, "paragraph", embedder, max_chars=20
    )
    assert paragraph_count == 3
    assert fixed_count > paragraph_count
    hits = impl.search_cosine(db, text, embedder, strategy="paragraph", limit=1)
    assert hits[0]["source"] == "note:long"
