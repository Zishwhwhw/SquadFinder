from datetime import date, timedelta

import pytest

from app.auth import COOKIE, Profile, save_profile
from app.db import SessionLocal
from app.models import User

PROJECT = {
    "title": "Mapa kampusu",
    "description": "Dostępne trasy między salami",
    "course_name": "Projekt zespołowy",
    "deadline": str(date.today() + timedelta(days=12)),
    "availability": ["2-3"],
    "slots": [
        {"role_name": "Frontend", "required_skills": ["React"]},
        {"role_name": "QA", "required_skills": ["pytest"]},
    ],
}


@pytest.fixture
def accounts(client):
    tokens = {}
    for name, role, tech in [
        ("Ola", "Backend", "python"),
        ("Jan", "Frontend", "react"),
        ("Ada", "QA", "pytest"),
    ]:
        result = client.post(
            "/api/register",
            json={"name": name, "password": "test-1234", "email": name + "@example.org"},
        )
        user = result.json()
        tokens[name] = client.cookies.get(COOKIE)
        with SessionLocal() as db:
            save_profile(
                db.get(User, user["id"]),
                Profile(
                    name=name,
                    field="Informatyka",
                    year=3,
                    primary_role=role,
                    skills={tech: 4},
                    availability=["2-3"],
                ),
                db,
            )
            db.commit()

    def switch(name):
        client.cookies.clear()
        if name:
            client.cookies.set(COOKIE, tokens[name])
        return client

    switch("Ola")
    return switch


def test_project_lifecycle_and_access(client, accounts):
    p = client.post("/api/projects", json=PROJECT).json()
    path = f"/api/projects/{p['id']}"
    assert p["leader"] and p["joined"]
    edit = PROJECT | {"status": "COMPLETED", "title": "Mapa uczelni"}
    assert accounts("Jan").put(path, json=edit).status_code == 403
    assert client.delete(path).status_code == 403
    assert accounts("Ola").put(path, json=edit).json()["recruiting"] is False
    assert client.delete(path).is_success
    assert accounts(None).get("/api/board").json() == {"projects": [], "requests": []}
    assert client.post("/api/projects", json=PROJECT).status_code == 401


def test_recruitment(client, accounts):
    p = client.post("/api/projects", json=PROJECT).json()
    first, second = [f"/api/slots/{s['id']}" for s in p["slots"]]
    rank = client.get(first + "/ranking").json()
    assert rank[0]["candidate"]["name"] == "Jan" and rank[0]["match"]["percent"] == 100
    assert "email" not in rank[0]["candidate"]
    assert client.post(first + "/requests", json={}).status_code == 409
    assert accounts("Jan").get(first + "/ranking").status_code == 403
    assert client.post(first + "/requests", json={"candidate_id": 3}).status_code == 403
    rid = client.post(first + "/requests", json={"message": "Cześć"}).json()["id"]
    assert client.post(first + "/requests", json={}).status_code == 409
    assert client.post(second + "/requests", json={}).is_success
    answer = f"/api/requests/{rid}/decision"
    assert client.post(answer, json={"accept": True}).status_code == 403
    assert accounts("Ada").post(first + "/requests", json={}).is_success
    assert accounts(None).get("/api/board").json()["requests"] == []
    assert accounts("Ola").post(answer, json={"accept": True}).json()["status"] == "ACCEPTED"
    assert client.post(answer, json={"accept": True}).status_code == 409
    assert client.delete(f"/api/projects/{p['id']}").status_code == 409
    assert sorted(row["status"] for row in client.get("/api/board").json()["requests"]) == [
        "ACCEPTED",
        "REJECTED",
        "REJECTED",
    ]
    candidate = client.get(second + "/ranking").json()[0]["candidate"]
    invite = client.post(second + "/requests", json={"candidate_id": candidate["id"]}).json()["id"]
    answer = f"/api/requests/{invite}/decision"
    assert client.post(answer, json={"accept": True}).status_code == 403
    assert accounts("Ada").post(answer, json={"accept": True}).is_success
    final = client.get("/api/board").json()["projects"][0]
    assert final["status"] == "IN_PROGRESS" and final["joined"]
    assert [s["member"] for s in final["slots"]] == ["Jan", "Ada"]


def test_rejection(client, accounts):
    first = client.post("/api/projects", json=PROJECT).json()["slots"][0]["id"]
    rid = accounts("Jan").post(f"/api/slots/{first}/requests", json={}).json()["id"]
    answer = f"/api/requests/{rid}/decision"
    assert accounts("Ola").post(answer, json={"accept": False}).json() == {"status": "REJECTED"}
    assert client.post(answer, json={"accept": True}).status_code == 409


def test_chat(client, accounts):
    from starlette.websockets import WebSocketDisconnect

    p = client.post("/api/projects", json=PROJECT).json()
    path = f"/api/projects/{p['id']}/chat"
    headers = {"origin": "http://testserver"}
    with (
        pytest.raises(WebSocketDisconnect),
        client.websocket_connect(path, headers={"origin": "https://other.invalid"}),
    ):
        pass
    with (
        pytest.raises(WebSocketDisconnect),
        accounts("Jan").websocket_connect(path, headers=headers),
    ):
        pass
    sid = p["slots"][0]["id"]
    rid = client.post(f"/api/slots/{sid}/requests", json={}).json()["id"]
    accounts("Ola").post(f"/api/requests/{rid}/decision", json={"accept": True})
    with client.websocket_connect(path, headers=headers) as a:
        assert a.receive_json() == []
        with accounts("Jan").websocket_connect(path, headers=headers) as b:
            assert b.receive_json() == []
            b.send_text("Hej, zespole!")
            msg = a.receive_json()
            assert msg == b.receive_json()
            assert msg[0]["text"] == "Hej, zespole!" and msg[0]["name"] == "Jan"
    with client.websocket_connect(path, headers=headers) as retry:
        assert retry.receive_json() == msg


def test_telegram_pairing_and_event(client, accounts, monkeypatch):
    from app import projects, telegram

    sent = []
    monkeypatch.setattr(telegram, "TOKEN", "fake")
    monkeypatch.setattr(telegram, "BOT", "test_bot")
    monkeypatch.setattr(telegram, "HOOK", "example")
    monkeypatch.setattr(telegram, "notify", lambda chat, text: sent.append((chat, text)))
    monkeypatch.setattr(projects, "notify", telegram.notify)
    code = client.post("/api/telegram/link").json()["url"].split("=")[-1]
    data = {"message": {"chat": {"type": "private", "id": 123}, "text": "/start " + code}}
    headers = {"X-Telegram-Bot-Api-Secret-Token": "example", "X-Squad": ""}
    path = "/api/telegram/webhook"
    assert client.post(path, json=data).status_code == 403
    assert client.post(path, headers=headers, json=data).is_success
    assert client.get("/api/me").json()["telegram_connected"]
    sid = client.post("/api/projects", json=PROJECT).json()["slots"][0]["id"]
    assert accounts("Jan").post(f"/api/slots/{sid}/requests", json={}).is_success
    assert sent[-1] == ("123", "Zgłoszenie · Mapa kampusu · Frontend")
    accounts("Ola").delete("/api/telegram/link")
    client.post(path, headers=headers, json=data)
    assert not client.get("/api/me").json()["telegram_connected"]


def test_demo(client):
    from app.seed import seed

    assert seed() and not seed()
    assert len(client.get("/api/board").json()["projects"]) == 6
    assert client.post(
        "/api/login", json={"email": "demo1@example.org", "password": "SquadDemo!"}
    ).is_success
    assert client.get("/api/board").json()["projects"][-1]["leader"]


def test_equal_candidates_use_stable_order(client, accounts):
    project = client.post("/api/projects", json=PROJECT).json()
    path = f"/api/slots/{project['slots'][0]['id']}/ranking"
    jan = accounts("Jan").get("/api/me").json()
    fields = {key: jan[key] for key in ("field", "year", "skills", "primary_role", "availability")}
    assert accounts("Ada").put("/api/me", json={**fields, "name": "Ada"}).is_success
    result = accounts("Ola").get(path).json()
    assert [row["match"]["percent"] for row in result] == [100, 100]
    assert [row["candidate"]["name"] for row in result] == ["Jan", "Ada"]
    assert client.get(path).json() == result


def test_history_window(client, accounts):
    from app.models import Message

    p = client.post("/api/projects", json=PROJECT).json()
    uid = client.get("/api/me").json()["id"]
    with SessionLocal() as db:
        db.add_all(Message(project_id=p["id"], sender_id=uid, text=str(i)) for i in range(103))
        db.commit()
    with client.websocket_connect(
        f"/api/projects/{p['id']}/chat", headers={"origin": "http://testserver"}
    ) as socket:
        assert [m["text"] for m in socket.receive_json()] == [str(i) for i in range(3, 103)]


def test_telegram_expiry_and_stop(client, accounts, monkeypatch):
    from app import telegram

    clock = [0]
    monkeypatch.setattr(telegram, "monotonic", lambda: clock[0])
    monkeypatch.setattr(telegram, "links", {})
    monkeypatch.setattr(telegram, "TOKEN", "dummy")
    monkeypatch.setattr(telegram, "BOT", "dummy")
    monkeypatch.setattr(telegram, "HOOK", "test-hook")
    monkeypatch.setattr(telegram, "notify", lambda *_: None)

    def start():
        return "/start " + client.post("/api/telegram/link").json()["url"].split("=")[-1]

    def receive(text):
        msg = {"chat": {"type": "private", "id": 111}, "text": text}
        response = client.post(
            "/api/telegram/webhook",
            json={"message": msg},
            headers={"X-Telegram-Bot-Api-Secret-Token": "test-hook"},
        )
        assert response.is_success
        return client.get("/api/me").json()["telegram_connected"]

    stale = start()
    clock[0] += 301
    assert not receive(stale)
    assert receive(start())
    assert not receive("/stop")
