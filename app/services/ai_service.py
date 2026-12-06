# app/services/ai_service.py
import httpx
import json
import os
from dotenv import load_dotenv
from app.ai.brain import water_thinker 

load_dotenv()

class WaterAIService:
    def __init__(self):
        self.api_key = os.getenv("GROQ_API_KEY")
        self.url = "https://api.groq.com/openai/v1/chat/completions"
        
        # --- UPDATED MODEL CONFIGURATION (Based on active Groq registry) ---
        # 20B tier for ultra-fast execution (~1-2 seconds)
        self.FAST_MODEL = "openai/gpt-oss-20b"
        
        # 120B tier optimized for deep intelligence, reasoning, and reflection (5-10 seconds)
        self.SMART_MODEL = "openai/gpt-oss-120b"

    def _select_model(self, user_text: str) -> str:
        """
        Logic: Scans the message to decide if we need the 'Big Brain'.
        """
        # Keywords that require high intelligence
        complexity_triggers = [
            "analyze", "plan", "complex", "code", "summarize", 
            "explain", "why", "how", "solve", "logic", "reflection"
        ]
        
        # 1. Trigger Smart Model if message is long (> 200 chars)
        if len(user_text) > 200:
            return self.SMART_MODEL
        
        # 2. Trigger Smart Model if complex keywords are present
        user_text_lower = user_text.lower()
        if any(trigger in user_text_lower for trigger in complexity_triggers):
            return self.SMART_MODEL
        
        # 3. Otherwise, use the Fast Model for standard conversation
        return self.FAST_MODEL

    async def get_response(self, user_text: str, history: str = "", context: str = ""):
        selected_model = self._select_model(user_text)
        
        messages = water_thinker.prepare_messages(user_text, history, context)

        payload = {
            "model": selected_model,
            "messages": messages,
            "response_format": { "type": "json_object" },
            "temperature": 0.3 
        }
        
        headers = {
            "Authorization": f"Bearer {self.api_key}", 
            "Content-Type": "application/json"
        }

        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.post(self.url, json=payload, headers=headers)
                if response.status_code != 200:
                    # This prints the exact reason Groq rejected the request to your terminal
                    print(f" GROQ API ERROR: {response.status_code} - {response.text}")
                    return self._fallback_error(f"Groq {response.status_code}: {response.text}")

                raw_content = response.json()["choices"][0]["message"]["content"]
                
                # CLEANING: Strip markdown and whitespace
                cleaned = raw_content.replace("```json", "").replace("```", "").strip()
                
                try:
                    data = json.loads(cleaned)
                    # Safety: Ensure the key fields exist even if the AI misses them
                    if "inner_monologue" not in data:
                        data["inner_monologue"] = "No explicit reflection recorded."
                    if "requires_approval" not in data:
                        data["requires_approval"] = False
                        
                    return data
                except json.JSONDecodeError:
                    # RECOVERY: If JSON is still broken, wrap the text safely
                    return self._fallback_error("JSON Parse Error", partial_text=cleaned)

        except Exception as e:
            return self._fallback_error(str(e))

    def _fallback_error(self, error_msg, partial_text=None):
        """
        Humane Fallback: Now includes Phase 1 fields to prevent 
        the Orchestrator from breaking.
        """
        return {
            "intent": "casual",
            "response_text": partial_text if partial_text else f"I'm adjusting my focus... ({error_msg})",
            "new_fact": None,
            "inner_monologue": f"CRITICAL ERROR: {error_msg}. Entering safety mode.",
            "requires_approval": False,
            "tool_proposal": None
        }

ai_service = WaterAIService()