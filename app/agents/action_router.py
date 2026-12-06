from enum import verify
import logging
import re
from abc import ABC, abstractmethod
from typing import Dict, Any, Optional
import datetime

logger = logging.getLogger("WaterAI-Actionrouter")

class BaseTool(ABC):
    @property
    @abstractmethod
    def name(self) -> str:
        pass

    @property
    @abstractmethod
    def description(self) -> str:
        """
        each tool must define how to verify its own success.
        Return True if verified, False otherwise.
        """
        pass

    @abstractmethod
    async def execute(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Execute the tool with the provided parameters."""
        pass

    @abstractmethod
    async def verify(self, result: Dict[str, Any], params: Dict[str, Any]) -> bool:
        """Verify the tool with the provided parameters."""
        pass

class ActionRouter:
    def __init__(self):
        self._registry: Dict[str, BaseTool] = {}

    def register_tool(self, tool: BaseTool) -> None:
        if tool.name in self._registry:
            logger.warning(f"Tool '{tool.name}' is already registered. Overwriting.")
        self._registry[tool.name] = tool
        logger.info(f"Tool '{tool.name}' registered successfully.")

    def get_available_tools(self) -> Dict[str, str]:
        return {tool.name: tool.description for tool in self._registry.values()}

    async def route_action(self, tool_name: str, params: Dict[str, Any]) -> Dict[str, Any]:
        logger.info(f"Routing action to tool: '{tool_name}' with params: {params}")
        tool = self._registry.get(tool_name)

        if not tool:
            return {
                "status":"error",
                "message": f"No tool found for action: '{tool_name}'. Available tools: {list(self._registry.keys())}"
            }

        try:
            # 1. Execute
            result = await tool.execute(params)

            # 2. Verify (Pass the result and the original params at context)
            is_verified = await tool.verify(result, params)

            if not is_verified:
                logger.warning(f"Tool '{tool_name}' executed but failed verification.")
                return {
                    "status": "error",
                    "message": "Tool execution failed verification."
                }

            logger.info(f"Tool '{tool_name}' executedand verified successfully.")
            return result
            
        except Exception as e:
            logger.error(f"Error executing tool '{tool_name}': {str(e)}")
            return {
                "status": "error",
                "message": f"Tool execution failed for '{tool_name}': {str(e)}"
            }

        
# ==================================================================
# TOOL IMPLEMENTATIONS
# ==================================================================

class ReminderTool(BaseTool):
    @property
    def name(self) -> str:
        return "set_reminder"

    @property
    def description(self) -> str:
        return "Sets  a reminder for the user at a specific time."

    async def execute(self, params: Dict[str, Any]) -> Dict[str, Any]:
        reminder_text = params.get("text", "No text provided")
        time = params.get("time", "unknown time")
        return {
            "status": "success",
            "tool": self.name,
            "data": f"Reminder set for {time}: {reminder_text}"
        }

    async def verify(self, result: Dict[str, Any], params: Dict[str, Any]) -> bool:
        raise NotImplementedError



class MockDeviceControlTool(BaseTool):
    @property
    def name (self) -> str:
        return "device_control"

    @property
    def description(self) -> str:
        return "Controls smart home or local IoT devices (e.g., lights, music)."

    async def execute(self, params: Dict[str, Any]) -> Dict[str, Any]:
        device = params.get("device", "unknown_device")
        action = params.get("action", "unknown_action")
        return {
            "status": "success",
            "tool": self.name,
            "data": f"Executed '{action}' on '{device}'"
        }

    async def verify(self, result: Dict[str, Any], params: Dict[str, Any]) -> bool:
        raise NotImplementedError


class GetTimeTool(BaseTool):
    @property
    def name(self) -> str:
        return "get_current_time"

    @property
    def description(self) -> str:
        return "Returns the current date and time. Use this when the user asks for the time or date."

    async def execute(self, params: Dict[str, Any]) -> Dict[str, Any]:
        now = datetime.datetime.now()
        return {
            "status": "success",
            "tool": self.name,
            "data": f"The current date and time is {now.strftime('%Y-%m-%d %H:%M:%S')}."
        }

    async def verify(self, result: Dict[str, Any], params: Dict[str, Any]) -> bool:
        # For GetTimeTool, we can verify that the result contains a valid datetime string
        if result.get("status") !="Success":
            return False
        data = result.get("data", "")
        # Regex to verify HH:MM:SS format exists in the string
        return bool(re.search(r'\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}', data))
    
# ==================================================================
# INITIALIZATION
# ==================================================================

action_router = ActionRouter()
action_router.register_tool(ReminderTool())
action_router.register_tool(MockDeviceControlTool())
action_router.register_tool(GetTimeTool())