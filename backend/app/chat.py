import asyncio
from collections import defaultdict
from datetime import UTC
from urllib.parse import urlsplit

from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from sqlalchemy import select
from starlette.concurrency import run_in_threadpool

from .auth import COOKIE, session_user
from .db import SessionLocal
from .models import Message, Project
from .projects import member

router = APIRouter()
rooms: dict[int, set[WebSocket]] = defaultdict(set)


def serialize(row: Message):
    return {
        "id": row.id,
        "name": row.sender.name,
        "sender_id": row.sender_id,
        "text": row.text,
        "created_at": row.created_at.replace(tzinfo=UTC).isoformat(),
    }


def exchange(pid: int, token: str | None, text: str | None = None):
    with SessionLocal() as db:
        user = session_user(db, token)
        p = db.get(Project, pid)
        if not user or not p or not member(p, user.id):
            return None
        if text is None:
            rows = db.scalars(
                select(Message)
                .where(Message.project_id == pid)
                .order_by(Message.id.desc())
                .limit(100)
            )
            return [serialize(m) for m in rows][::-1]
        row = Message(project_id=pid, sender=user, text=text)
        db.add(row)
        db.commit()
        return [serialize(row)]


@router.websocket("/api/projects/{pid}/chat")
async def chat(socket: WebSocket, pid: int):
    origin = urlsplit(socket.headers.get("origin", ""))
    if origin.scheme not in ("http", "https") or origin.netloc != socket.headers.get("host"):
        return await socket.close(code=1008)
    token = socket.cookies.get(COOKIE)
    history = await run_in_threadpool(exchange, pid, token)
    if history is None:
        return await socket.close(code=1008)
    await socket.accept()
    room = rooms[pid]
    room.add(socket)
    try:
        # Pick up any writes committed between access verification and joining the room.
        current = await run_in_threadpool(exchange, pid, token)
        if current is None:
            return await socket.close(code=1008)
        await socket.send_json(current)
        while True:
            text = (await asyncio.wait_for(socket.receive_text(), timeout=3600)).strip()
            if not 1 <= len(text) <= 1500:
                return await socket.close(code=1008)
            event = await run_in_threadpool(exchange, pid, token, text)
            if event is None:
                return await socket.close(code=1008)
            for recipient in list(room):
                try:
                    await asyncio.wait_for(recipient.send_json(event), timeout=3)
                except (WebSocketDisconnect, RuntimeError, TimeoutError):
                    room.discard(recipient)
    except WebSocketDisconnect:
        pass
    except TimeoutError:
        await socket.close(code=1000)
    finally:
        room.discard(socket)
        if not room:
            rooms.pop(pid, None)
