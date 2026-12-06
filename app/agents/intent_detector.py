# app/agents/intent_detector.py
from pydantic import ValidationError

from app.schemas import WaterResponse


class IntentDetector:
    def validate_proposal(self, ai_proposal: dict):
        if not isinstance(ai_proposal, dict):
            return False, "Malformed JSON"

        try:
            validated = WaterResponse.model_validate(ai_proposal)
        except ValidationError as exc:
            return False, f"Schema validation failed: {exc.errors()}"

        if validated.requires_approval and not validated.tool_proposal:
            return False, "Approval-required response is missing tool_proposal"

        if not validated.requires_approval and validated.tool_proposal is not None:
            return False, "tool_proposal must be null when requires_approval is false"

        return True, "Valid"

intent_detector = IntentDetector()
