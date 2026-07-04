"""Tiny CLI so the room can see the assistant answer live.

    python -m src.cli
    python -m src.cli "When is property tax due?"
"""
import sys

from .assistant import ask


def _show(question: str) -> None:
    r = ask(question)
    print()
    if r.escalate:
        print("  \u2192 Routing you to a BBMP officer \u2014 I can't answer this reliably.")
        if r.answer.strip():
            print(f"     (best guess: {r.answer})")
    else:
        print(f"  {r.answer}")
    print(f"  [topic={r.topic}  confidence={r.confidence:.2f}  "
          f"cites={r.citations}]")
    print()


def main() -> None:
    if len(sys.argv) > 1:
        _show(" ".join(sys.argv[1:]))
        return
    print("Nagrik Sahayak \u2014 ask about BBMP services. Ctrl-C to exit.")
    try:
        while True:
            q = input("\nyou > ").strip()
            if q:
                _show(q)
    except (KeyboardInterrupt, EOFError):
        print("\nbye")


if __name__ == "__main__":
    main()