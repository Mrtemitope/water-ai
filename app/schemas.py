from typing import Any, Dict, Literal, Optional

from pydantic import BaseModel, Field


class WaterResponse(BaseModel):
    # The hidden reasoning layer used to shape tone, urgency, and context.
    inner_monologue: str = Field(
        description="Internal reasoning that helps Water interpret tone, context, and strategy."
    )

    # The user-facing response that is safe to render or speak aloud.
    response_text: str = Field(
        description="The final response that should be shown or spoken to the user."
    )

    # Human-in-the-loop safety gate for any external or tool-based action.
    requires_approval: bool = Field(
        description="True when Water is proposing an external action or tool use that needs explicit approval."
    )

    # Proposed tool payload when an approval step is required.
    tool_proposal: Optional[Dict[str, Any]] = Field(
        default=None,
        description="Tool name and arguments when requires_approval is true."
    )

    # The current top-level intent category.
    intent: Literal["outreach", "academic", "freelance", "research", "memory", "casual"] = Field(
        description="The high-level category of the current interaction."
    )

    # A single high-signal memory Water wants to save after responding.
    new_fact: Optional[str] = Field(
        default=None,
        description="A concise, high-value fact to store for future context."
    )
