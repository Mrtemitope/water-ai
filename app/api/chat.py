from fastapi import APIRouter, BackgroundTasks, Depends
from app.services.mem0_service import water_memory
from app.services.ai_service import ai_service
# Import your existing Postgres session/user logic here

router = APIRouter()

@router.post("/chat")
async def chat_with_water(user_id: str, message: str, background_tasks: BackgroundTasks):
    """
    Experimental semantic-memory route.
    Not mounted in app.main during the SQL-first v1 phase.
    """
    # 1. RECALL: Search the 'Brain Extension' for relevant facts
    # We ask Mem0: "What do we know about what the user just said?"
    past_memories = water_memory.recall(user_id, message)
    
    # Convert list of memories to a clean string for the AI
    context_string = "\n".join(past_memories) if past_memories else "No prior specific memories."

    # 2. THINK: Generate the response via Groq (ai_service)
    # We pass the 'context_string' into the prompt logic we built earlier
    ai_response = await ai_service.get_response(
        user_text=message, 
        history="", # You can pull recent SQL history here too
        context=context_string
    )

    # 3. LEARN (Lazy Sync): Save new facts in the background
    # This happens AFTER the user gets their reply, so it's 0ms delay for the user.
    new_insight = ai_response.get("new_fact")
    if new_insight and new_insight != "null":
        background_tasks.add_task(water_memory.store, user_id, new_insight)

    # 4. RESPOND: The user gets the reply immediately
    return {
        "inner_monologue": ai_response.get("inner_monologue"),
        "response_text": ai_response.get("response_text"),
        "requires_approval": ai_response.get("requires_approval"),
        "mem0_status": water_memory.status()
    }
