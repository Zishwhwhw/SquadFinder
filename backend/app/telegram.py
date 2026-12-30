"""Połączenie konta wyłącznie po użyciu jednorazowego linku w prywatnym czacie."""

import logging
import os
import secrets
from time import monotonic

import httpx
from fastapi import APIRouter, BackgroundTasks, Header, HTTPException
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from .auth import Current
from .db import DB
from .models import User

router = APIRouter(prefix="/api/telegram")
TOKEN = os.getenv("TELEGRAM_TOKEN")
BOT = os.getenv("TELEGRAM_BOT")
HOOK = os.getenv("TELEGRAM_SECRET")
links: dict[str, tuple[int, float]] = {}


async def notify(chat: str | None, text: str):
    if TOKEN and chat:
        try:
            async with httpx.AsyncClient(timeout=5) as client:
                response = await client.post(
                    f"https://api.telegram.org/bot{TOKEN}/sendMessage",
                    json={"chat_id": chat, "text": text},
                )
                response.raise_for_status()
        except httpx.HTTPError:
            logging.getLogger(__name__).warning("Nie udało się dostarczyć powiadomienia Telegram")


def revoke(uid: int):
    for code, (owner, expiry) in list(links.items()):
        if owner == uid or expiry < monotonic():
            links.pop(code, None)


@router.post("/link")
async def connect(user: Current):
    if not (TOKEN and HOOK and BOT):
        raise HTTPException(503, "Bot Telegram nie jest skonfigurowany.")
    revoke(user.id)
    code = secrets.token_urlsafe(24)
    links[code] = (user.id, monotonic() + 300)
    return {"url": f"https://t.me/{BOT}?start={code}"}


@router.delete("/link")
async def disconnect(user: Current, db: DB):
    revoke(user.id)
    user.telegram_chat = None
    db.commit()
    return {"ok": True}


@router.post("/webhook")
async def webhook(
    payload: dict,
    db: DB,
    tasks: BackgroundTasks,
    x_telegram_bot_api_secret_token: str = Header(default=""),
):
    if not HOOK or not secrets.compare_digest(x_telegram_bot_api_secret_token, HOOK):
        raise HTTPException(403, "Nieprawidłowy webhook")
    msg = payload.get("message", {})
    chat = msg.get("chat", {})
    text = msg.get("text", "")
    if chat.get("type") != "private" or not chat.get("id"):
        return {"ok": True}
    chat_id = str(chat["id"])
    if text.startswith("/start "):
        uid, expiry = links.pop(text[7:], (0, 0))
        user = db.get(User, uid) if expiry > monotonic() else None
        if user:
            user.telegram_chat = chat_id
            try:
                db.commit()
                tasks.add_task(
                    notify, chat_id, "Połączono z kontem SquadFinder. /stop wyłącza powiadomienia."
                )
            except IntegrityError:
                db.rollback()
                tasks.add_task(notify, chat_id, "Ten czat ma już połączone konto. Użyj /stop.")
    elif text == "/stop":
        user = db.scalar(select(User).where(User.telegram_chat == chat_id))
        if user:
            user.telegram_chat = None
            db.commit()
    return {"ok": True}
