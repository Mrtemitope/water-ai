# app/services/ai_service.py
import httpx
import json
import os
from dotenv import load_dotenv

# Load the .env file variables
load_dotenv()

class WaterAIService:
    def __init__(self):
        # 🛡️ SECURITY: Pulling the actual key from .env
        self.api_key = os.getenv("GROQ_API_KEY")
        self.url = "https://api.groq.com/openai/v1/chat/completions"

    async def get_response(self, user_text: str, history: list = None, context: str = ""):
        system_prompt = (
            "You are Water AI. Use the provided LONG-TERM MEMORY to answer accurately. "
            "If the user shares new personal information or facts, extract them into a JSON field called 'new_fact'. "
            "Only extract 'new_fact' if the info is a meaningful personal preference, identity, or detail. "
            "Respond ONLY as a valid JSON object."
        )
        
        messages = [{"role": "system", "content": f"{system_prompt}\nContext: {context}"}]
        if history:
            messages.extend(history)
        messages.append({"role": "user", "content": user_text})

        payload = {
            "model": "llama-3.3-70b-versatile",
            "messages": messages,
            "response_format": { "type": "json_object" },
            "temperature": 0.2
        }
        
        headers = {"Authorization": f"Bearer {self.api_key}", "Content-Type": "application/json"}

        try:
            async with httpx.AsyncClient(timeout=25.0) as client:
                response = await client.post(self.url, json=payload, headers=headers)
                
                if response.status_code != 200:
                    return self._fallback_error(f"Groq API returned {response.status_code}")

                # Return the parsed dictionary directly
                content = response.json()["choices"][0]["message"]["content"]
                return json.loads(content)

        except Exception as e:
            return self._fallback_error(str(e))

    def _fallback_error(self, error_msg):
        return {
            "intent": "conversation",
            "proposal": "error",
            "response_text": f"My brain is offline: {error_msg}"
        }

ai_service = WaterAIService()