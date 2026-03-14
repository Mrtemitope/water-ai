# app/memory.py
from sqlalchemy.orm import Session
from app import models

def get_session_history(db: Session, session_uuid: str, limit: int = 50):
    # 1. Find the session in the DB
    chat_session = db.query(models.Session).filter(models.Session.session_uuid == session_uuid).first()
    
    if not chat_session:
        return []
    
    # 2. Get the messages (Limited to 50 for elite memory)
    messages = db.query(models.Message)\
        .filter(models.Message.session_id == chat_session.id)\
        .order_by(models.Message.timestamp.desc())\
        .limit(limit).all()[::-1]
    
    return [{"role": m.role, "content": m.content} for m in messages]

def save_message(db: Session, session_uuid: str, role: str, content: str):
    chat_session = db.query(models.Session).filter(models.Session.session_uuid == session_uuid).first()
    if chat_session:
        new_msg = models.Message(session_id=chat_session.id, role=role, content=content)
        db.add(new_msg)
        db.commit()