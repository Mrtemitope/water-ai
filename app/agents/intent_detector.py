# app/agents/intent_detector.py

ALLOWED_INTENTS = ["conversation", "action", "memory"]
ALLOWED_ACTIONS = ["none", "reminder"]
REQUIRED_FIELDS = ["intent", "action_type", "proposal", "response_text"]

class IntentDetector:
    def validate_proposal(self, ai_proposal: dict):
        # 1. Structural Check (Does the JSON have everything?)
        if not isinstance(ai_proposal, dict):
            return False, "Malformed JSON"
        
        for field in REQUIRED_FIELDS:
            if field not in ai_proposal:
                return False, f"Missing field: {field}"

        # 2. Safety Check (Is the action allowed?)
        intent = ai_proposal.get("intent")
        action = ai_proposal.get("action_type")

        if intent not in ALLOWED_INTENTS:
            return False, f"Invalid intent: {intent}"
        
        if intent == "action" and action not in ALLOWED_ACTIONS:
            return False, f"Unauthorized action: {action}"

        return True, "Valid"

intent_detector = IntentDetector()