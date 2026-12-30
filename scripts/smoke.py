"""Sprawdzenie zbudowanego UI i API bez nasłuchiwania na porcie."""

import re
import sys
from pathlib import Path

from fastapi.testclient import TestClient

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backend"))
from app.main import app

with TestClient(app, headers={"X-Squad": "1"}) as client:
    html = client.get("/")
    assert html.is_success and "Znajdź swój zespół" in html.text
    assets = set(re.findall(r'(?:src|href)="(/_next/[^"]+\.(?:js|css))"', html.text))
    assert assets and all(client.get(asset).is_success for asset in assets)
    assert client.get("/api/health").json() == {"ok": True}
    assert client.post(
        "/api/login", json={"email": "demo1@example.org", "password": "SquadDemo!"}
    ).is_success
    projects = client.get("/api/board").json()["projects"]
    assert (
        projects and client.get("/api/session").json()["email"] == "demo1@example.org"
    )
    print(f"OK · {len(assets)} plików UI · {len(projects)} projektów · sesja działa")
