"""The first layer, end to end: role + grounding + structure + guardrail.

    ask("When is property tax due?") -> AssistantReply

The four framing rules from the workshop live here as code:
  1. Narrow job     -> SYSTEM instruction pins it to one task.
  2. Ground answers -> only the retrieved KB blocks go into the prompt.
  3. Say I-dont-know -> low confidence flips `escalate` on.
  4. Structured out  -> response_schema=AssistantReply.
"""
from google.genai import types

from . import config
from .client import get_client
from .knowledge import retrieve
from .schema import AssistantReply

SYSTEM = f"""You are Nagrik Sahayak, an assistant for {config.SCOPE}.

Rules:
- Answer ONLY from the CONTEXT provided in the user message.
- If the context does not contain the answer, or the question is outside
  {config.SCOPE}, leave `answer` empty, set `escalate` true, and set a low
  `confidence`.
- Never invent fees, dates, phone numbers, or portal names.
- Be concise, neutral, and respectful. Write for a general audience.
- Put the topic labels you used into `citations`."""


def _build_prompt(question: str, context: list[tuple[str, str]]) -> str:
    if context:
        blocks = "\n\n".join(f"[{topic}]\n{body}" for topic, body in context)
    else:
        blocks = "(no matching context found)"
    return f"CONTEXT:\n{blocks}\n\nCITIZEN QUESTION:\n{question}"


def ask(question: str) -> AssistantReply:
    """Answer a citizen question, grounded and structured."""
    context = retrieve(question)
    prompt = _build_prompt(question, context)

    response = get_client().models.generate_content(
        model=config.MODEL,
        contents=prompt,
        config=types.GenerateContentConfig(
            system_instruction=SYSTEM,
            temperature=config.TEMPERATURE,
            response_mime_type="application/json",
            response_schema=AssistantReply,
        ),
    )

    reply: AssistantReply = response.parsed

    # Guardrail: trust the model's own confidence, but enforce the floor.
    # An empty answer or thin context is always an escalation.
    if reply.confidence < config.ESCALATE_BELOW or not reply.answer.strip():
        reply.escalate = True

    return reply
