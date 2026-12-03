"""Deterministic stand-ins so tests never call OpenAI."""

import hashlib
import math
from types import SimpleNamespace


def hash_embedder(dim: int = 32):
    """Return a pure function of the text. Identical text => identical vector."""

    def embed(texts: list[str]) -> list[list[float]]:
        vectors: list[list[float]] = []
        for text in texts:
            digest = hashlib.sha256(text.encode()).digest()
            raw = [((digest[i % len(digest)] / 127.5) - 1.0) for i in range(dim)]
            norm = math.sqrt(sum(value * value for value in raw)) or 1.0
            vectors.append([value / norm for value in raw])
        return vectors

    return embed


def one_hot(index: int, dim: int = 8) -> list[float]:
    vector = [0.0] * dim
    vector[index] = 1.0
    return vector


class FakeClient:
    """Minimal ``client.chat.completions.create`` stand-in.

    Returns ``content`` from every call and records kwargs on ``calls``.
    """

    def __init__(self, content: str) -> None:
        self.calls: list[dict] = []
        self._content = content
        self.chat = self

    @property
    def completions(self) -> "FakeClient":
        return self

    def create(self, **kwargs: object) -> SimpleNamespace:
        self.calls.append(kwargs)
        message = SimpleNamespace(content=self._content)
        choice = SimpleNamespace(message=message)
        return SimpleNamespace(choices=[choice])
