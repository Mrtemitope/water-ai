# app/main.py

import os
from pathlib import Path
from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from groq import Groq
from dotenv import load_dotenv

# Internal imports
from app.database import get_db
from app import models

# 1. Configuration & Path Safety
env_path = Path(__file__).resolve().parent.parent / '.env'
load_dotenv(dotenv_path=env_path)

client = Groq(api_key=os.getenv("GROQ_API_KEY"))

app = FastAPI(title="Water Ai - Persistent Intelligence")

@app.get("/")
def read_root():
    return {"status": "Water AI is flowing", "version": "1.0.0"}

# 2. The Intelligent Chat Endpoint
@app.post("/chat/{session_uuid}")
async def chat(session_uuid: str, message: str, username: str = "Temitope", db: Session = Depends(get_db)):
    # --- A. User & Session Management ---
    user = db.query(models.User).filter(models.User.username == username).first()
    if not user:
        user = models.User(username=username)
        db.add(user)
        db.commit()
        db.refresh(user)

    chat_session = db.query(models.Session).filter(models.Session.session_uuid == session_uuid).first()
    if not chat_session:
        chat_session = models.Session(session_uuid=session_uuid, user_id=user.id)
        db.add(chat_session)
        db.commit()
        db.refresh(chat_session)

    # --- B. Save User Message ---
    user_msg = models.Message(session_id=chat_session.id, role="user", content=message)
    db.add(user_msg)
    db.commit()

    # --- C. Retrieve Chat History (The "Memory" Step) ---
    # We fetch the last 10 messages to keep Groq updated on the context
    past_messages = db.query(models.Message)\
        .filter(models.Message.session_id == chat_session.id)\
        .order_by(models.Message.timestamp.asc())\
        .limit(10)\
        .all()

    # Format the history for Groq
    groq_messages = [{"role": m.role, "content": m.content} for m in past_messages]

    # --- D. Groq Inference ---
    try:
        completion = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=groq_messages,
        )
        ai_response = completion.choices[0].message.content

        # --- E. Save AI Response ---
        ai_msg = models.Message(session_id=chat_session.id, role="assistant", content=ai_response)
        db.add(ai_msg)
        db.commit()

        return {
            "session_uuid": session_uuid,
            "response": ai_response,
            "memory_usage": f"{len(groq_messages)} messages"
        }

    except Exception as e:
        print(f"Inference Error: {e}")
        raise HTTPException(status_code=500, detail="The brain is tired. Check logs.")