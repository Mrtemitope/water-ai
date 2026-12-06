# app/agents/test_orchestrator.py
import asyncio
import json
from unittest.mock import MagicMock, patch, AsyncMock # <-- ADDED AsyncMock
from app.agents.orchestrator import orchestrator
from app.agents.action_router import action_router
from app.ai.brain import water_thinker
from app.schemas import WaterResponse

def test_schema_contract():
    print("--- 1. Testing Pydantic Schema Contract ---")
    mock_ai_output = {
        "inner_monologue": "The user sounds like they are in a hurry to study. I will be direct.",
        "response_text": "I've gathered your CSC 235 past questions. Ready to start?",
        "requires_approval": False,
        "tool_proposal": None,
        "intent": "academic",
        "new_fact": None
    }

    try:
        validated_data = WaterResponse(**mock_ai_output)
        print(" SUCCESS: Contract Validated.")
        print(f"   AI Thought: {validated_data.inner_monologue}")
        print(f"   AI Said: {validated_data.response_text}\n")
    except Exception as e:
        print(f" FAILED: The AI broke the contract. Error: {e}\n")

def test_action_router_registry():
    print("--- 2. Testing ActionRouter Registry ---")
    available_tools = action_router.get_available_tools()
    print(f"   Registered Tools: {list(available_tools.keys())}")
    
    if "set_reminder" in available_tools and "device_control" in available_tools:
        print(" SUCCESS: Tools registered correctly via BaseTool pattern.\n")
    else:
        print(" FAILED: Tools missing from registry.\n")

def test_brain_prompt_injection():
    print("--- 3. Testing Brain Dynamic Prompt Injection ---")
    messages = water_thinker.prepare_messages("Hello", history="", context="")
    system_prompt = messages[0]["content"]
    
    if "set_reminder" in system_prompt and "device_control" in system_prompt:
        print(" SUCCESS: Tools dynamically injected into SYSTEM_PROMPT.\n")
    else:
        print(" FAILED: Tools not found in system prompt.\n")

async def test_orchestrator_flow():
    print("--- 4. Testing Orchestrator Flow (Mocked DB & Mem0) ---")
    
    # 1. Mock Database and Session
    mock_db = MagicMock()
    mock_session = MagicMock()
    mock_session.owner = MagicMock(id=1, username="TestUser")
    mock_db.query.return_value.filter.return_value.first.return_value = mock_session
    
    # 2. Patch external dependencies
    # Notice we patch 'ai_service.get_response' specifically with new_callable=AsyncMock
    with patch('app.memory.get_session_history', return_value=[]), \
         patch('app.memory.save_message'), \
         patch('app.agents.orchestrator.water_memory') as mock_mem0, \
         patch('app.agents.orchestrator.ai_service.get_response', new_callable=AsyncMock) as mock_get_response:
        
        # Simulate Mem0 being offline (tests graceful fallback)
        mock_mem0.available = False 
        
        # AsyncMock correctly handles the 'await' in the orchestrator
        mock_get_response.return_value = {
            "inner_monologue": "Testing...",
            "response_text": "Test response successful.",
            "requires_approval": False,
            "tool_proposal": None,
            "intent": "casual",
            "new_fact": None
        }
        
        try:
            result = await orchestrator.route_request(mock_db, "test-uuid-123", "Hello Water")
            if result.get("status") == "success":
                print(" SUCCESS: Orchestrator processed request without errors.")
                print(f"   Response: {result.get('text')}\n")
            else:
                print(f" FAILED: Orchestrator returned error status: {result}\n")
        except Exception as e:
            print(f" FAILED: Orchestrator threw an exception: {e}\n")

if __name__ == "__main__":
    print("🌊 STARTING WATER AI v1.1 INTEGRATION TESTS...\n")
    test_schema_contract()
    test_action_router_registry()
    test_brain_prompt_injection()
    asyncio.run(test_orchestrator_flow())
    print("🏁 TESTS COMPLETED.")