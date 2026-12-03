"""Lesson 4 checks. The LLM client is a fake. OpenAI() must not run."""

from lab.fakes import FakeClient, hash_embedder, one_hot


def _refuse_openai(*args, **kwargs):
    raise AssertionError("OpenAI() must not be called when a client is injected")


def test_full_text_hit_wins_hybrid_ranking(db, impl):
    embedder = hash_embedder(32)
    impl.ensure_rag_schema(db, dim=32)
    impl.index_passages(
        db,
        [
            {"source": "note:a", "content": "alpha body about compilers"},
            {"source": "note:b", "content": "beta body about budgets"},
            {"source": "note:w", "content": "Grace wants a security whitepaper before procurement"},
            {"source": "note:c", "content": "unrelated cobalt workshop notes"},
            {"source": "note:d", "content": "another filler paragraph about calendars"},
        ],
        embedder,
    )
    hits = impl.hybrid_search(db, "whitepaper", embedder, limit=5)
    assert hits[0]["source"] == "note:w"
    assert hits[0]["score"] > 0


def test_vector_hit_when_full_text_matches_nothing(db, impl):
    def embedder(texts: list[str]) -> list[list[float]]:
        vectors = []
        for text in texts:
            if text == "ALPHAQUERY" or text.startswith("alpha "):
                vectors.append(one_hot(0))
            else:
                vectors.append(one_hot(1))
        return vectors

    impl.ensure_rag_schema(db, dim=8)
    impl.index_passages(
        db,
        [
            {"source": "note:alpha", "content": "alpha body zzzz"},
            {"source": "note:other", "content": "calendar filler about dates"},
        ],
        embedder,
    )
    hits = impl.hybrid_search(db, "ALPHAQUERY", embedder, limit=2)
    assert hits[0]["source"] == "note:alpha"


def test_reranker_reorders_hits(db, impl):
    embedder = hash_embedder(16)
    impl.ensure_rag_schema(db, dim=16)
    impl.index_passages(
        db,
        [
            {"source": "note:1", "content": "first passage about compilers"},
            {"source": "note:2", "content": "second passage about budgets"},
        ],
        embedder,
    )
    plain = impl.hybrid_search(db, "compilers", embedder, limit=2)
    flipped = impl.hybrid_search(
        db,
        "compilers",
        embedder,
        limit=2,
        reranker=lambda query, hits: list(reversed(hits)),
    )
    assert [hit["source"] for hit in flipped] == list(reversed([hit["source"] for hit in plain]))
    assert len(plain) == 2


def test_answer_cites_passages_and_does_not_call_openai(impl, monkeypatch):
    monkeypatch.setenv("OPENAI_MODEL", "unit-test-model")
    monkeypatch.setattr(impl, "OpenAI", _refuse_openai)
    client = FakeClient("They will prepay [note:2].")
    passages = [
        {"source": "note:2", "content": "Analytical Engines will prepay."},
        {"source": "note:9", "content": "Contact Miriam Chen."},
    ]
    result = impl.answer_question("Who will prepay?", passages, client=client)
    assert result["model"] == "unit-test-model"
    assert result["text"] == "They will prepay [note:2]."
    assert [item["source"] for item in result["citations"]] == ["note:2", "note:9"]
    call = client.calls[0]
    assert call["model"] == "unit-test-model"
    prompt = call["messages"][1]["content"]
    assert "note:2" in prompt and "note:9" in prompt
    assert "Analytical Engines will prepay." in prompt


def test_explicit_model_overrides_env(impl, monkeypatch):
    monkeypatch.setenv("OPENAI_MODEL", "from-env")
    monkeypatch.setattr(impl, "OpenAI", _refuse_openai)
    client = FakeClient("ok")
    result = impl.answer_question(
        "q",
        [{"source": "note:1", "content": "body"}],
        client=client,
        model="from-argument",
    )
    assert result["model"] == "from-argument"
    assert client.calls[0]["model"] == "from-argument"
    assert client.calls[0]["temperature"] == 0
