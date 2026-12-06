import json
import asyncio
from app.services.ai_service import ai_service
from app.services.mem0_service import water_memory

async def run_stress_test():
    print("🌊 STARTING WATER OMEGA STRESS TEST...")
    
    user_id = "ui_student_001"
    print(f"[SYSTEM]: Mem0 status -> {water_memory.status()}")
    
    # 1. MOCK MESSY TRANSCRIPTION (Simulating bad voice-to-text)
    # Note: 'csc', 'ui', and 'fiverr' are in your memory. 
    # Let's see if it fixes the typos and remembers the context.
    garbled_input = "yo watr... am so tired from dat csc class at ui... anyway rember dat ebuk covr i was workin on for fiverr? i think i need to add mor gold to it... wat u think??"
    
    print(f"\n[USER VOICE]: {garbled_input}")
    
    # 2. RECALL PHASE
    print("\n[SYSTEM]: Recalling memories...")
    memories = water_memory.recall(user_id, garbled_input)
    context = "\n".join(memories)
    
    # 3. EXECUTION PHASE
    print("[SYSTEM]: Thinking (Omega Logic)...")
    response_json = await ai_service.get_response(
        user_text=garbled_input,
        history="",
        context=context
    )
    
    # 4. ANALYSIS
    print("\n" + "="*50)
    print("💎 WATER'S INTERNAL REFLECTION:")
    print(response_json.get("inner_monologue"))
    
    print("\n🗣️ WATER'S RESPONSE:")
    print(response_json.get("response_text"))
    
    print("\n🧠 NEW MEMORY DETECTED:")
    print(response_json.get("new_fact"))
    print("="*50)

    # CHECKLIST FOR SUCCESS:
    # 1. Did it mention 'ebook cover' or 'fiverr' without echoing?
    # 2. Did it ignore the "ebuk" and "dat" typos?
    # 3. Did it end with a question?
    # 4. Is the tone sharp and helpful?
    # 5. Did the response include the Water v1 contract fields?

if __name__ == "__main__":
    asyncio.run(run_stress_test())
