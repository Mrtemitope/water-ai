# app/ai/brain.py
from app.ai.prompts import SYSTEM_PROMPT

class WaterBrain:
    def __init__(self):
        # We KEEP your centralized prompt from prompts.py
        self.system_prompt = SYSTEM_PROMPT
        
        # NEW: The "Working Memory" list
        self.chat_history = []

    def prepare_messages(self, user_input: str):
        """
        Formats the conversation for the LLM, now including history.
        """
        # 1. Start with the foundational rules
        messages = [{"role": "system", "content": self.system_prompt}]
        
        # 2. Add the history (last 10 exchanges to keep it focused)
        for entry in self.chat_history[-10:]:
            messages.append(entry)
            
        # 3. Add the brand new message from the user
        messages.append({"role": "user", "content": user_input})
        
        return messages

    def add_to_memory(self, user_text: str, ai_text: str):
        """Stores the exchange in the Working Memory."""
        self.chat_history.append({"role": "user", "content": user_text})
        self.chat_history.append({"role": "assistant", "content": ai_text})

# --- THE MISSING INGREDIENT ---
# This instance name MUST be 'water_thinker' so ai_service.py can use it
water_thinker = WaterBrain()