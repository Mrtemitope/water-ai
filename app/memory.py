# app/memory.py
from sqlalchemy.orm import Session
from app import models

def get_session_history(db: Session, session_uuid: str, limit: int = 50):
    chat_session = db.query(models.Session).filter(models.Session.session_uuid == session_uuid).first()
    if not chat_session:
        return []
    
    # Get last 50 messages
    messages = db.query(models.Message)\
        .filter(models.Message.session_id == chat_session.id)\
        .order_by(models.Message.timestamp.desc())\
        .limit(limit).all()[::-1]
    
    formatted_history = []
    for m in messages:
        content = m.content
        # --- THE SAFETY VALVE ---
        # If a single message (like the roadmap) is over 1000 characters, 
        # we truncate it for the 'Context' so it doesn't cause a 413 error.
        if len(content) > 1000:
            content = content[:1000] + "... [Content truncated for memory space]"
            
        formatted_history.append({"role": m.role, "content": content})
        
    return formatted_history

def save_message(db: Session, session_uuid: str, role: str, content: str):
    chat_session = db.query(models.Session).filter(models.Session.session_uuid == session_uuid).first()
    if chat_session:
        new_msg = models.Message(session_id=chat_session.id, role=role, content=content)
        db.add(new_msg)
        db.commit()