# Nagrik Sahayak — a citizen-facing AI assistant (Layer 1)

A minimal, **grounded** assistant that answers questions about Bengaluru
municipal services (BBMP) using Gemini via Google AI Studio. Built live at GDG
to show how to frame a citizen-facing AI problem and ship a trustworthy first
layer — grounded answers, structured output, and an escalation guardrail.

```
you > When is property tax due?

  BBMP property tax is due between 1 April and 30 April. Paying in full before
  30 April gives a 5% rebate; late payment adds 2% interest per month.
  [topic=property-tax  confidence=0.92  cites=['property-tax']]

you > How do I renew my passport?

  → Routing you to a BBMP officer — I can't answer this reliably.
  [topic=out-of-scope  confidence=0.20  cites=[]]
```

## Setup (2 minutes)

```bash
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt

# Get a free key at https://aistudio.google.com/app/apikey
export GEMINI_API_KEY="your-key"        # Windows: set GEMINI_API_KEY=your-key
```

## Run

```bash
python -m src.cli                                   # interactive
python -m src.cli "How do I report a missed garbage pickup?"
pytest -q                                           # the 3-question eval
```

## How it works

```
question ──▶ retrieve()      pick relevant KB blocks   (src/knowledge.py)
         ──▶ build prompt     system + context + question (src/assistant.py)
         ──▶ Gemini            structured JSON out        (response_schema)
         ──▶ AssistantReply    answer/topic/confidence/escalate (src/schema.py)
         ──▶ guardrail         low confidence -> escalate
```

The four framing rules are enforced in code, not in prose:
1. **Narrow job** — the system instruction pins the assistant to one task.
2. **Ground answers** — only retrieved KB blocks enter the prompt; nothing else.
3. **Say "I don't know"** — confidence below the floor flips `escalate` on.
4. **Structured, not chatty** — `response_schema=AssistantReply` every time.

## Build it yourself — 5 commits

The repo is meant to be typed live. Each step is a working program.

| # | Add | File | Point |
|---|-----|------|-------|
| 1 | First Gemini call | `src/client.py` | Prove the key works: `generate_content` → text. |
| 2 | Give it a role | `SYSTEM` in `src/assistant.py` | System instruction sets scope + tone. |
| 3 | Ground it | `src/knowledge.py`, `data/knowledge_base.md` | Retrieve context; put only that in the prompt. |
| 4 | Structure the answer | `src/schema.py` | Pydantic `response_schema` → `response.parsed`. |
| 5 | The guardrail + loop | `src/cli.py`, guardrail in `assistant.ask` | Escalate on low confidence; wire up the CLI. |

### Commit 1 — hello Gemini
```python
from google import genai
client = genai.Client()  # reads GEMINI_API_KEY
print(client.models.generate_content(
    model="gemini-2.5-flash", contents="Say hi to a GDG audience in one line."
).text)
```

### Commit 2 — a role
```python
from google.genai import types
resp = client.models.generate_content(
    model="gemini-2.5-flash",
    contents="When is property tax due?",
    config=types.GenerateContentConfig(
        system_instruction="You are a BBMP services assistant. Be concise and neutral.",
    ),
)
```
Ask an off-topic question here (e.g. a movie recommendation) — it still answers.
That failure motivates commit 3.

### Commit 3 — grounding
Add `data/knowledge_base.md` and `retrieve()`. Now the prompt is
`CONTEXT + QUESTION`, and the system instruction says *answer only from context*.
Re-ask the off-topic question: it now has nothing to stand on.

### Commit 4 — structure
Define `AssistantReply` and pass `response_schema=AssistantReply`. Read
`response.parsed` — a typed object, not a string.

### Commit 5 — guardrail + CLI
In `ask()`, force `escalate=True` when confidence is below the floor or the
answer is empty. Wire `src/cli.py` to print the answer or the escalation line.

## What's deliberately NOT here (the next layers)

- **Layer 2:** real retrieval — embeddings + vector search over many documents.
- **Layer 3:** function calling — check a *live* bill status, file a grievance.
- **Layer 4:** multilingual + voice (Kannada / Hindi).
- **Layer 5:** production — Cloud Run, request logging, an automated eval suite.

## Layout

```
nagrik-assistant/
├── data/knowledge_base.md     # ground truth (6 civic topics)
├── src/
│   ├── config.py              # model, temperature, scope, escalation floor
│   ├── client.py              # cached Gemini client
│   ├── knowledge.py           # load + keyword retrieval
│   ├── schema.py              # AssistantReply (Pydantic)
│   ├── assistant.py           # ask(): prompt -> Gemini -> parsed -> guardrail
│   └── cli.py                 # live-demo chat loop
└── tests/test_smoke.py        # 3-question eval
```

Not legal or official BBMP advice; sample data for teaching only.