# app/main.py
import os
import logging
from typing import Any, Dict, cast

from fastapi import FastAPI, Depends, HTTPException, UploadFile, File, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse, FileResponse

try:
    from sqlalchemy.orm import Session
except ModuleNotFoundError:
    from typing import Any as Session

from app.database import get_db
from app.agents.orchestrator import orchestrator
from app import models
from app.services.voice_service import voice_service
from app.agents.action_router import action_router
from app.mcp_gateway.server import router as mcp_router
from app import memory
from app.models import PendingAction
from pydantic import BaseModel


class ToolApprovalRequest(BaseModel):
    tool_name: str
    tool_args: dict


logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("WaterAI_Backend")


GLOBAL_RAM_CACHE = {}


app = FastAPI(title="Water AI - Orchestrated Intelligence")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
    )

app.include_router(mcp_router)

def ensure_user_and_session(db: Session, session_uuid: str, username: str = "Temitope"):
    user = db.query(models.User).filter(models.User.username == username).first()
    if not user:
        user = models.User(username=username)
        db.add(user)
        db.commit()
        db.refresh(user)

    session = db.query(models.Session).filter(models.Session.session_uuid == session_uuid).first()
    if not session:
        session = models.Session(session_uuid=session_uuid, user_id=user.id)
        db.add(session)
        db.commit()
        db.refresh(session)

    return user, session

@app.post("/voice/transcribe")
async def transcribe_voice(
    file: UploadFile = File(...), 
    username: str = "Temitope",
    db: Session = Depends(get_db)
):
    user = db.query(models.User).filter(models.User.username == username).first()
    user_context = f"User name is {user.username}." if user else ""
    
    text = await voice_service.transcribe(file, user_context=user_context)
    return {"text": text}

if not os.path.exists("static"):
    os.makedirs("static")

app.mount("/static", StaticFiles(directory="static"), name="static")

@app.get("/")
async def read_root():
    """
    Health check endpoint to confirm Water AI backend is running.
    """
    return {"status": "online", "message": "Water AI backend is flowing smoothly!"}

@app.websocket("/ws/chat/{session_uuid}")
async def websocket_chat(
    websocket: WebSocket, 
    session_uuid: str, 
    db: Session = Depends(get_db)
):
    await websocket.accept()
    ensure_user_and_session(db, session_uuid)
    
    GLOBAL_RAM_CACHE[session_uuid] = {"status": "active"}
    logger.info(f"Water AI: WebSocket Session {session_uuid} connected.")

    try:
        while True:
            message = await websocket.receive_text()
            result = await orchestrator.route_request(db, session_uuid, message)           
            await websocket.send_json(result)

    except WebSocketDisconnect:
        logger.info(f"Water AI: Session {session_uuid} disconnected.")
        if session_uuid in GLOBAL_RAM_CACHE:
            del GLOBAL_RAM_CACHE[session_uuid]
        logger.info(f"Water AI: RAM Cleared for {session_uuid}. Ready for next connection.")

@app.post("/chat/{session_uuid}")
async def chat(session_uuid: str, message: str, username: str = "Temitope", db: Session = Depends(get_db)):
    ensure_user_and_session(db, session_uuid, username=username)

    try:
        result = await orchestrator.route_request(db, session_uuid, message)
        return result
    except Exception as e:
        print(f"CRITICAL: Orchestration Error: {e}")
        raise HTTPException(status_code=500, detail="The Water AI brain encountered an error.")

@app.post("/approve/{session_uuid}")
async def approve_tool(
    session_uuid: str,
    action_id: int,
    approved: bool,
    db: Session = Depends(get_db)
):
    # 1. Fetch the pending action
    action = db.query(PendingAction).filter(
        PendingAction.id == action_id,
        PendingAction.session_uuid == session_uuid,
        PendingAction.status == "PENDING"
    ).first()

    if not action:
        raise HTTPException(status_code=404, detail="Pending action not found or already processed.")

    if not approved:
        setattr(action, "status", "REJECTED")
        db.commit()
        return {"status": "rejected", "text": "Action cancelled by user."}

    # 2. User approved: Execute the tool via the router
    setattr(action, "status", "APPROVED")
    db.commit()

    result = await action_router.route_action(
        cast(str, action.tool_name), cast(Dict[str, Any], action.arguments)
    )

    if result.get("status") == "success":
        setattr(action, "status", "COMPLETED")
        setattr(action, "result", result.get("data"))
        response_text = f" Successfully executed: {result.get('data')}"
    else:
        setattr(action, "status", "FAILED")
        setattr(action, "result", cast(str, result.get("message") or "Unknown error"))
        response_text = f"Failed to execute tool: {result.get('message')}"

    memory.save_message(db, session_uuid, "assistant", response_text)

    return {
        "status": action.status,
        "response_text": response_text,
        "details": result
    }
