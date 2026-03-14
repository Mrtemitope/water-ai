# app/agents/orchestrator.py
from app.services.ai_service import ai_service
from app.agents.intent_detector import intent_detector
from app.security.audit_log import audit_logger
from app import memory, models

class WaterOrchestrator:
    async def route_request(self, db, session_uuid: str, user_message: str):
        # 1. IDENTIFY USER & SESSION
        session = db.query(models.Session).filter(models.Session.session_uuid == session_uuid).first()
        user = session.owner

        # 2. FETCH MEMORY (Short-term & Long-term)
        history = memory.get_session_history(db, session_uuid)
        user_facts = db.query(models.UserKnowledge).filter(models.UserKnowledge.user_id == user.id).all()
        fact_str = "\n".join([f"- {f.fact}" for f in user_facts])
        
        # 3. PROPOSE
        context = f"LONG-TERM MEMORY:\n{fact_str}\n\nCHAT HISTORY:\n{history}"
        proposal = await ai_service.get_response(user_message, history=history, context=context)
        
        # 4. KNOWLEDGE EXTRACTION (The "Selective Filter" will be handled by the AI prompt)
        if "new_fact" in proposal and proposal["new_fact"]:
            new_fact = models.UserKnowledge(user_id=user.id, fact=proposal["new_fact"])
            db.add(new_fact)
            db.commit()

        # 5. VALIDATE & LOG
        is_valid, reason = intent_detector.validate_proposal(proposal)
        if not is_valid:
            audit_logger.log_event(user.username, "error", str(proposal), "REJECTED")
            return {"status": "error", "message": reason}

        audit_logger.log_event(user.username, proposal["intent"], proposal["proposal"], "LOGGED")
        
        # Persist conversation
        memory.save_message(db, session_uuid, "user", user_message)
        memory.save_message(db, session_uuid, "assistant", proposal["response_text"])

        return {"status": "success", "text": proposal["response_text"]}

orchestrator = WaterOrchestrator()