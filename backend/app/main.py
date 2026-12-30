from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from sqlalchemy import text

from . import auth, chat, github, projects, telegram
from .db import DB

app = FastAPI(title="SquadFinder", version="1.0")
app.include_router(auth.router)
app.include_router(github.router)
app.include_router(projects.router)
app.include_router(chat.router)
app.include_router(telegram.router)


@app.middleware("http")
async def same_origin(request: Request, call_next):
    if (
        request.method not in ("GET", "HEAD", "OPTIONS")
        and request.url.path != "/api/telegram/webhook"
        and request.headers.get("x-squad") != "1"
    ):
        return JSONResponse({"detail": "Brak nagłówka X-Squad"}, status_code=403)
    response = await call_next(request)
    if request.url.path.startswith("/api/"):
        response.headers["Cache-Control"] = "no-store"
    return response


@app.exception_handler(RequestValidationError)
async def validation_error(request, exc):
    err = exc.errors()[0]
    field = ".".join(str(part) for part in err["loc"][1:])
    reason = (
        err["msg"].removeprefix("Value error, ")
        if err["type"] == "value_error"
        else "Sprawdź dane formularza"
    )
    return JSONResponse({"detail": f"{field} — {reason}" if field else reason}, status_code=422)


@app.get("/api/health")
def health(db: DB):
    db.execute(text("SELECT 1"))
    return {"ok": True}


def mount_ui():
    import os
    from pathlib import Path

    from fastapi.staticfiles import StaticFiles

    root = Path(os.getenv("UI_DIR", Path(__file__).resolve().parents[2] / "frontend" / "out"))
    if (root / "index.html").is_file():
        app.mount("/", StaticFiles(directory=root, html=True), name="frontend")


mount_ui()
