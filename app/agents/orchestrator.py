import json
from app.services.ai_service import ai_service
from app.agents.intent_detector import intent_detector
from app.security.audit_log import audit_logger
from app import memory, models

class WaterOrchestrator:
    async def route_request(self, db, session_uuid: str, user_message: str):
        session = db.query(models.Session).filter(models.Session.session_uuid == session_uuid).first()
        if not session:
            return {"status": "error", "text": "Session not found."}
        user = session.owner

        history = memory.get_session_history(db, session_uuid, limit=6)
        
        user_facts = db.query(models.UserKnowledge)\
            .filter(models.UserKnowledge.user_id == user.id)\
            .order_by(models.UserKnowledge.id.desc())\
            .limit(5).all()
        
        fact_str = "\n".join([f.fact for f in user_facts]) if user_facts else "No prior memory."
        
        context = f"LONG-TERM MEMORY:\n{fact_str}\n\nRECENT CHAT HISTORY:\n{history}"
        if len(context) > 4000:
            context = context[:4000] + "\n...[Context pruned]"

        proposal = await ai_service.get_response(user_message, history=str(history), context=context)

        defaults = {
            "intent": "casual",
            "response_text": "I'm focusing my thoughts...",
            "new_fact": None,
            "inner_monologue": "Processing context...",
            "requires_approval": False,
            "tool_proposal": None
        }
        for key, value in defaults.items():
            if key not in proposal:
                proposal[key] = value

        if proposal.get("new_fact"):
            clean_fact = str(proposal["new_fact"])
            exists = db.query(models.UserKnowledge).filter(models.UserKnowledge.fact == clean_fact).first()
            if not exists:
                db.add(models.UserKnowledge(user_id=user.id, fact=clean_fact, category="general"))
                db.commit()

        is_valid, reason = intent_detector.validate_proposal(proposal)
        if not is_valid:
            return {"status": "success", "text": proposal.get("response_text", "I hit a snag.")}

        if proposal.get("requires_approval") is True:
            audit_logger.log_event(user.username, "TOOL_PROPOSAL", str(proposal.get("tool_proposal")), "AWAITING_APPROVAL")
            memory.save_message(db, session_uuid, "user", user_message)
            return {
                "status": "AWAITING_USER_APPROVAL",
                "inner_monologue": proposal.get("inner_monologue"),
                "proposal": proposal.get("tool_proposal"),
                "speech_hint": proposal.get("response_text", "I have a plan, but I need your permission.")
            }

        audit_logger.log_event(user.username, proposal["intent"], proposal["response_text"], "LOGGED")
        memory.save_message(db, session_uuid, "user", user_message)
        memory.save_message(db, session_uuid, "assistant", proposal["response_text"])

        return {"status": "success", "text": proposal["response_text"]}

orchestrator = WaterOrchestrator()