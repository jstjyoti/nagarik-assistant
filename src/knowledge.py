"""Load the knowledge base and pick the passages relevant to a question.

Layer 1 keeps retrieval deliberately dumb: split the KB into topic blocks and
score each block by keyword overlap with the question. It is transparent,
needs no vector store, and is enough to *ground* the model. Layer 2 replaces
`retrieve` with embeddings + semantic search — the rest of the app is unchanged.
"""
import re
from pathlib import Path

KB_PATH = Path(__file__).resolve().parent.parent / "data" / "knowledge_base.md"

# Words too common to help matching.
_STOP = {
    "the", "a", "an", "is", "are", "do", "i", "to", "of", "for", "how",
    "what", "when", "where", "my", "in", "on", "and", "can", "get", "need",
}


def _blocks() -> list[tuple[str, str]]:
    """Return [(topic, text)] parsed from the '## topic' headings in the KB."""
    raw = KB_PATH.read_text(encoding="utf-8")
    out: list[tuple[str, str]] = []
    for chunk in re.split(r"^## ", raw, flags=re.MULTILINE)[1:]:
        head, _, body = chunk.partition("\n")
        body = "\n".join(
            ln for ln in body.splitlines() if ln.strip() and not ln.startswith("#")
        ).strip()
        if body:
            out.append((head.strip(), body))
    return out


def _tokens(text: str) -> set[str]:
    return {w for w in re.findall(r"[a-z]+", text.lower()) if w not in _STOP}


def retrieve(question: str, k: int = 2) -> list[tuple[str, str]]:
    """Return the top-k KB blocks most relevant to the question."""
    q = _tokens(question)
    scored = [
        (len(q & _tokens(topic + " " + body)), topic, body)
        for topic, body in _blocks()
    ]
    scored.sort(key=lambda t: t[0], reverse=True)
    return [(topic, body) for score, topic, body in scored[:k] if score > 0]