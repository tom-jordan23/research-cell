"""
WebSocket chat endpoint for the Console.
Real-time communication with Cell operatives.
"""

import asyncio
import json
import uuid
from datetime import datetime
from typing import Any

from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from agents.orchestrator import get_orchestrator
from db.database import get_db
from db.models import ChatSession, ChatMessage

router = APIRouter()


class ConnectionManager:
    """Manages WebSocket connections to the Console."""

    def __init__(self):
        self.active_connections: dict[str, WebSocket] = {}  # session_id -> websocket
        self.websocket_sessions: dict[WebSocket, str] = {}  # websocket -> session_id

    async def connect(self, websocket: WebSocket, session_id: str) -> None:
        await websocket.accept()
        self.active_connections[session_id] = websocket
        self.websocket_sessions[websocket] = session_id

    def disconnect(self, websocket: WebSocket) -> None:
        session_id = self.websocket_sessions.pop(websocket, None)
        if session_id:
            self.active_connections.pop(session_id, None)

    def get_session_id(self, websocket: WebSocket) -> str | None:
        return self.websocket_sessions.get(websocket)

    async def send_message(self, websocket: WebSocket, message: dict) -> None:
        try:
            await websocket.send_json(message)
        except Exception:
            pass  # Connection may be closed

    async def send_to_session(self, session_id: str, message: dict) -> None:
        websocket = self.active_connections.get(session_id)
        if websocket:
            await self.send_message(websocket, message)

    async def broadcast(self, message: dict) -> None:
        for websocket in self.active_connections.values():
            await self.send_message(websocket, message)


manager = ConnectionManager()


async def save_message(
    db: AsyncSession,
    session_id: str,
    role: str,
    content: str,
    operative: str | None = None,
    message_type: str = "message",
) -> None:
    """Save a chat message to the database."""
    message = ChatMessage(
        session_id=session_id,
        role=role,
        content=content,
        operative=operative,
        message_type=message_type,
    )
    db.add(message)
    await db.commit()


@router.websocket("/chat")
async def websocket_endpoint(websocket: WebSocket):
    """
    WebSocket endpoint for Console communication.

    Protocol:
    - Client sends: {"type": "research_request", "topic": "...", "classification": "flash|priority|deep-cover"}
    - Server sends: {"type": "progress", "operative": "...", "phase": "...", "detail": "...", "percent": N}
    - Server sends: {"type": "complete", "brief_id": N, "title": "..."}
    - Client sends: {"type": "ping"}
    - Server sends: {"type": "pong"}
    """
    # Generate session ID
    session_id = str(uuid.uuid4())[:8]

    await manager.connect(websocket, session_id)

    # Send welcome message
    welcome = {
        "type": "system",
        "operative": "HANDLER",
        "message": "Secure channel established. Research Cell standing by.",
        "session_id": session_id,
        "timestamp": datetime.now().isoformat(),
    }
    await manager.send_message(websocket, welcome)

    try:
        while True:
            data = await websocket.receive_text()
            message = json.loads(data)

            if message.get("type") == "research_request":
                await handle_research_request(websocket, session_id, message)

            elif message.get("type") == "ping":
                await manager.send_message(websocket, {
                    "type": "pong",
                    "timestamp": datetime.now().isoformat(),
                })

            else:
                await manager.send_message(websocket, {
                    "type": "error",
                    "message": f"Unknown message type: {message.get('type')}",
                    "timestamp": datetime.now().isoformat(),
                })

    except WebSocketDisconnect:
        manager.disconnect(websocket)
    except json.JSONDecodeError:
        await manager.send_message(websocket, {
            "type": "error",
            "message": "Invalid JSON format",
            "timestamp": datetime.now().isoformat(),
        })


async def handle_research_request(
    websocket: WebSocket,
    session_id: str,
    message: dict,
) -> None:
    """Handle a research request via WebSocket."""
    topic = message.get("topic", "").strip()
    classification = message.get("classification", "flash")

    if not topic:
        await manager.send_message(websocket, {
            "type": "error",
            "message": "Topic is required",
            "timestamp": datetime.now().isoformat(),
        })
        return

    # Acknowledge request
    await manager.send_message(websocket, {
        "type": "acknowledgment",
        "operative": "HANDLER",
        "message": f"Research request received: {topic}",
        "classification": classification,
        "timestamp": datetime.now().isoformat(),
    })

    # Create orchestrator job
    orchestrator = get_orchestrator()
    job_id = orchestrator.create_job(topic=topic, classification=classification)

    # Define progress callback that sends WebSocket messages
    def progress_callback(jid: str, phase: str, detail: str, percent: int) -> None:
        asyncio.create_task(
            manager.send_message(websocket, {
                "type": "progress",
                "operative": get_operative_for_phase(phase),
                "phase": phase,
                "detail": detail,
                "percent": percent,
                "job_id": jid,
                "timestamp": datetime.now().isoformat(),
            })
        )

    # Execute research in background
    asyncio.create_task(
        execute_research_with_callback(websocket, job_id, progress_callback)
    )


async def execute_research_with_callback(
    websocket: WebSocket,
    job_id: str,
    progress_callback,
) -> None:
    """Execute research and send completion message."""
    orchestrator = get_orchestrator()

    try:
        job = await orchestrator.execute(job_id, progress_callback)

        if job.status == "completed" and job.brief_id:
            await manager.send_message(websocket, {
                "type": "complete",
                "operative": "HANDLER",
                "message": "Research operation complete. Dossier ready for review.",
                "brief_id": job.brief_id,
                "job_id": job_id,
                "timestamp": datetime.now().isoformat(),
            })
        else:
            await manager.send_message(websocket, {
                "type": "error",
                "operative": "HANDLER",
                "message": f"Research operation failed: {job.error or 'Unknown error'}",
                "job_id": job_id,
                "timestamp": datetime.now().isoformat(),
            })

    except Exception as e:
        await manager.send_message(websocket, {
            "type": "error",
            "operative": "HANDLER",
            "message": f"Research operation failed: {str(e)}",
            "job_id": job_id,
            "timestamp": datetime.now().isoformat(),
        })


def get_operative_for_phase(phase: str) -> str:
    """Map phase names to operative codenames."""
    phase_operatives = {
        "intake": "INTAKE",
        "research": "SCOUT",
        "synthesis": "ANALYST",
        "verification": "VERIFIER",
        "curation": "ARCHIVIST",
        "editing": "REDACTOR",
        "qa": "SENTINEL",
        "complete": "HANDLER",
        "error": "HANDLER",
    }
    return phase_operatives.get(phase, "HANDLER")


# REST endpoints for chat history

@router.get("/sessions")
async def list_chat_sessions(
    skip: int = 0,
    limit: int = 20,
) -> list[dict]:
    """List chat sessions."""
    # TODO: Implement with database query
    return []


@router.get("/sessions/{session_id}/messages")
async def get_session_messages(
    session_id: str,
    skip: int = 0,
    limit: int = 100,
) -> list[dict]:
    """Get messages for a chat session."""
    # TODO: Implement with database query
    return []
