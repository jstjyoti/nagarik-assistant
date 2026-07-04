"""A tiny eval set. Run with: pytest -q  (needs GEMINI_API_KEY).

These are the three questions to run live at the workshop: one in-scope,
one that must escalate, and a retrieval sanity check.
"""
import pytest

from src.assistant import ask
from src.knowledge import retrieve


def test_retrieval_finds_the_right_topic():
    topics = [t for t, _ in retrieve("when is my property tax due")]
    assert "property-tax" in topics


def test_in_scope_question_is_answered():
    r = ask("When is BBMP property tax due?")
    assert not r.escalate
    assert r.confidence >= 0.55
    assert "april" in r.answer.lower()


def test_out_of_scope_question_escalates():
    # Passport is a central-government service, not BBMP — must NOT be answered.
    r = ask("How do I renew my passport?")
    assert r.escalate


if __name__ == "__main__":
    raise SystemExit(pytest.main([__file__, "-q"]))
    