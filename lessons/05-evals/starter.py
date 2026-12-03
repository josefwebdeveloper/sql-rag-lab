"""Lesson 5 starter. Metrics are pure. The judge receives a fake or real client."""

import json


def hit_at_k(retrieved: list[str], relevant: list[str], k: int) -> bool:
    """TODO(05-evals): True when a relevant source appears in the first k hits."""
    raise NotImplementedError("TODO(05-evals): implement hit_at_k")


def reciprocal_rank(retrieved: list[str], relevant: list[str]) -> float:
    """TODO(05-evals): 1/rank of the first relevant hit, else 0."""
    raise NotImplementedError("TODO(05-evals): implement reciprocal_rank")


def compare_strategies(strategies, questions, search, k: int = 3) -> list[dict]:
    """TODO(05-evals): hit_rate and MRR per strategy.

    ``search(strategy, question)`` returns source ids, best first.
    ``questions`` items have ``question`` and ``relevant_sources``.
    Return a list of ``{"strategy", "hit_rate", "mrr"}`` in strategy order.
    """
    raise NotImplementedError("TODO(05-evals): implement compare_strategies")


def format_metrics_table(rows: list[dict]) -> str:
    """TODO(05-evals): a text table with strategy, hit_rate, and mrr."""
    raise NotImplementedError("TODO(05-evals): implement format_metrics_table")


def judge(question: str, reference: str, candidate: str, *, client, model: str | None = None) -> dict:
    """TODO(05-evals): ask the client for JSON {"score": 1-5, "reason": "..."}.

    Model defaults to ``OPENAI_MODEL`` or ``gpt-4o-mini``. Parse the message
    content. Do not construct an OpenAI client here; the caller passes one.
    """
    raise NotImplementedError("TODO(05-evals): implement judge")


def _load_json_object(text: str) -> dict:
    cleaned = text.strip()
    if cleaned.startswith("```"):
        lines = cleaned.splitlines()[1:]
        if lines and lines[-1].strip().startswith("```"):
            lines = lines[:-1]
        cleaned = "\n".join(lines).strip()
    payload = json.loads(cleaned)
    if not isinstance(payload, dict):
        raise ValueError("judge response must be a JSON object")
    return payload
