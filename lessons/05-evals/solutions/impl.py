"""Hit-rate, MRR, a printed metrics table, and a mocked-friendly judge."""

import json
import os


def hit_at_k(retrieved: list[str], relevant: list[str], k: int) -> bool:
    if k < 1:
        raise ValueError("k must be >= 1")
    relevant_ids = set(relevant)
    return any(source in relevant_ids for source in retrieved[:k])


def reciprocal_rank(retrieved: list[str], relevant: list[str]) -> float:
    relevant_ids = set(relevant)
    for rank, source in enumerate(retrieved, start=1):
        if source in relevant_ids:
            return 1.0 / rank
    return 0.0


def compare_strategies(strategies, questions, search, k: int = 3) -> list[dict]:
    if not questions:
        raise ValueError("questions must not be empty")
    rows: list[dict] = []
    total = len(questions)
    for strategy in strategies:
        hits = 0.0
        reciprocal = 0.0
        for item in questions:
            found = list(search(strategy, item["question"]))
            relevant = item["relevant_sources"]
            if hit_at_k(found, relevant, k):
                hits += 1.0
            reciprocal += reciprocal_rank(found, relevant)
        rows.append(
            {
                "strategy": strategy,
                "hit_rate": hits / total,
                "mrr": reciprocal / total,
            }
        )
    return rows


def format_metrics_table(rows: list[dict]) -> str:
    header = f"{'strategy':<16} {'hit_rate':>10} {'mrr':>10}"
    lines = [header, "-" * len(header)]
    for row in rows:
        lines.append(f"{row['strategy']:<16} {row['hit_rate']:10.3f} {row['mrr']:10.3f}")
    return "\n".join(lines)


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


def judge(
    question: str,
    reference: str,
    candidate: str,
    *,
    client,
    model: str | None = None,
) -> dict:
    chosen = model or os.environ.get("OPENAI_MODEL", "gpt-4o-mini")
    response = client.chat.completions.create(
        model=chosen,
        temperature=0,
        messages=[
            {
                "role": "system",
                "content": (
                    'Grade the candidate against the reference. Return JSON '
                    '{"score": <int 1-5>, "reason": "<short>"} and nothing else. '
                    "5 means the same facts. 1 means unrelated or wrong."
                ),
            },
            {
                "role": "user",
                "content": json.dumps(
                    {
                        "question": question,
                        "reference": reference,
                        "candidate": candidate,
                    }
                ),
            },
        ],
    )
    payload = _load_json_object(response.choices[0].message.content)
    score = int(payload["score"])
    if score < 1 or score > 5:
        raise ValueError("judge score must be from 1 to 5")
    return {"score": score, "reason": str(payload["reason"])}
