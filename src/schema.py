"""The shape of every answer. Structured output is what turns a chatbot into
a component other systems can trust: a UI can render `escalate`, a logger can
store `confidence`, an analyst can group by `topic`.
"""
from pydantic import BaseModel, Field


class AssistantReply(BaseModel):
    answer: str = Field(
        description="Plain-language answer for the citizen. Empty if you cannot "
        "answer from the provided context."
    )
    topic: str = Field(
        description="Short category label, e.g. 'property-tax', 'water-bill', "
        "or 'out-of-scope'."
    )
    confidence: float = Field(
        ge=0.0, le=1.0,
        description="0-1 confidence that the answer is fully supported by the "
        "provided context.",
    )
    escalate: bool = Field(
        description="True if the question is out of scope, unsupported by the "
        "context, or needs a human official."
    )
    citations: list[str] = Field(
        default_factory=list,
        description="Topic labels of the context blocks used to answer.",
    )