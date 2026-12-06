# app/ai/brain.py
from app.constants import SYSTEM_PROMPT
from app.agents.action_router import action_router

class WaterBrain:
    def __init__(self):
        self.base_system_prompt = SYSTEM_PROMPT

    def prepare_messages(self, user_input: str, history: str = "", context: str = ""):
        """
        Responsibility: Package everything for the AI model.
        Elite Architecture: Combines Persona, Memory, History, and Dynamic Tools.
        Cognitive Instruction block to prevent instruction drift.
        """

        available_tools = action_router.get_available_tools()

        tools_text = "None available at the moment."
        if available_tools:
            tools_text = "\n".join([f"    - `{name}`: {desc}" for name, desc in available_tools.items()])

        dynamic_prompt = self.base_system_prompt.replace(
            "### OPERATIONAL CAPABILITIES & AVAILABLE TOOLS",
            f"### OPERATIONAL CAPABILITIES\n-  **Available Tools:**\n{tools_text}\n"
        )

        master_instruction = (
            f"{dynamic_prompt}\n\n"
            f"### DYNAMIC CONTEXT (Long-Term Memory)\n{context}\n\n"
            f"### RECENT CONVERSATION HISTORY\n{history}"
        )
        
        messages = [
            {"role": "system", "content": master_instruction},
            {"role": "user", "content": user_input}
        ]
        
        return messages

water_thinker = WaterBrain()