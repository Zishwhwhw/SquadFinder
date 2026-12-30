from fastapi import FastAPI
from sqlalchemy import text

from .db import DB

app = FastAPI(title="SquadFinder", version="1.0")


@app.get("/api/health")
def health(db: DB):
    db.execute(text("SELECT 1"))
    return {"ok": True}
