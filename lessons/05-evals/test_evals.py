"""Lesson 5 checks. Retrieval uses a keyword embedder, the judge is fake."""

import json
import math
import re
from pathlib import Path

import pytest

from lab.db import seed_crm
from lab.fakes import FakeClient
from lab.loader import load_lesson_module, solutions_enabled

GOLDEN_PATH = Path(__file__).parent / "golden.json"
TOKENS = [
    "march",
    "prepay",
    "november",
    "rotation",
    "offline",
    "renewal",
    "whitepaper",
    "10000",
    "miriam",
    "soc",
    "london",
    "frankfurt",
    "embedded",
    "rollback",
    "enigma",
    "february",
    "questionnaire",
    "arrears",
    "recordings",
    "mercury",
]


def _tokens(text: str) -> set[str]:
    return set(re.findall(r"[a-z0-9]+", text.casefold()))


def keyword_embedder(texts: list[str]) -> list[list[float]]:
    vectors: list[list[float]] = []
    for text in texts:
        words = _tokens(text)
        raw = [1.0 if token in words else 0.0 for token in TOKENS]
        if not any(raw):
            raw[0] = 0.01
        norm = math.sqrt(sum(value * value for value in raw)) or 1.0
        vectors.append([value / norm for value in raw])
    return vectors


def test_hit_rate_and_mrr(impl):
    assert impl.reciprocal_rank(["note:a", "note:b", "note:c"], ["note:b"]) == pytest.approx(0.5)
    assert impl.reciprocal_rank(["note:a"], ["note:z"]) == 0.0
    assert impl.hit_at_k(["note:a", "note:b"], ["note:b"], k=1) is False
    assert impl.hit_at_k(["note:a", "note:b"], ["note:b"], k=2) is True


def test_compare_strategies_and_table(impl):
    def search(strategy: str, question: str) -> list[str]:
        if strategy == "fixed":
            return ["note:1"] if "one" in question else ["note:9"]
        return ["note:2", "note:1"]

    questions = [
        {"question": "one", "relevant_sources": ["note:1"]},
        {"question": "two", "relevant_sources": ["note:2"]},
    ]
    rows = impl.compare_strategies(("fixed", "paragraph"), questions, search, k=1)
    table = impl.format_metrics_table(rows)
    assert rows[0] == {"strategy": "fixed", "hit_rate": pytest.approx(0.5), "mrr": pytest.approx(0.5)}
    assert rows[1]["strategy"] == "paragraph"
    assert rows[1]["hit_rate"] == pytest.approx(0.5)
    assert rows[1]["mrr"] == pytest.approx(0.75)
    assert "fixed" in table and "paragraph" in table
    assert "hit_rate" in table and "mrr" in table


def test_judge_parses_mocked_json(impl, monkeypatch):
    monkeypatch.setenv("OPENAI_MODEL", "judge-model")
    client = FakeClient('{"score": 4, "reason": "covers the discount"}')
    result = impl.judge(
        "Will they prepay?",
        "They prepay for 15 percent.",
        "The customer will prepay.",
        client=client,
    )
    assert result == {"score": 4, "reason": "covers the discount"}
    assert client.calls[0]["model"] == "judge-model"
    assert client.calls[0]["temperature"] == 0


def test_chunking_strategies_on_golden_notes(db, impl, pytestconfig):
    seed_crm(db)
    notes = db.execute("SELECT id, body FROM notes ORDER BY id").fetchall()
    golden = json.loads(GOLDEN_PATH.read_text(encoding="utf-8"))
    assert len(notes) == 20
    assert len(golden) == 20
    for index, token in enumerate(TOKENS):
        hits = [note_id for note_id, body in notes if token in _tokens(body)]
        assert hits == [index + 1], token
        question_tokens = [item for item in TOKENS if item in _tokens(golden[index]["question"])]
        assert question_tokens == [token]
        assert golden[index]["relevant_sources"] == [f"note:{index + 1}"]

    use_solutions = solutions_enabled(pytestconfig)
    lesson3 = load_lesson_module(
        Path(__file__).resolve().parents[1] / "03-embeddings-pgvector",
        use_solutions,
        "sql_rag_lesson03_from_eval_" + ("solution" if use_solutions else "starter"),
    )

    def search(strategy: str, question: str) -> list[str]:
        found = lesson3.search_cosine(
            db,
            question,
            keyword_embedder,
            strategy=strategy,
            limit=5,
        )
        return [hit["source"] for hit in found]

    lesson3.ensure_schema(db, dim=len(TOKENS))
    for note_id, body in notes:
        for strategy in ("fixed", "paragraph"):
            lesson3.ingest_text(
                db,
                f"note:{note_id}",
                body,
                strategy,
                keyword_embedder,
                size=500,
                overlap=40,
                max_chars=500,
            )
    rows = impl.compare_strategies(("fixed", "paragraph"), golden, search, k=3)
    table = impl.format_metrics_table(rows)
    print(table)
    assert [row["strategy"] for row in rows] == ["fixed", "paragraph"]
    assert rows[0]["hit_rate"] == pytest.approx(1.0)
    assert rows[0]["mrr"] == pytest.approx(1.0)
    assert rows[1]["hit_rate"] == pytest.approx(1.0)
    assert rows[1]["mrr"] == pytest.approx(1.0)
    assert "fixed" in table and "paragraph" in table
