REG = {"email": " Ola@example.org ", "name": "Ola Nowak", "password": "testing123"}
PROFILE = {
    "name": "Ola Nowak",
    "year": 3,
    "field": "Informatyka",
    "primary_role": "Backend",
    "skills": {"Python": 4, "SQL": 2},
    "availability": ["1-2", "3-3"],
}


def test_session_and_skill_matrix(client):
    assert client.get("/api/session").json() is None
    assert client.get("/api/me").status_code == 401
    result = client.post("/api/register", json=REG)
    assert result.status_code == 201
    assert "HttpOnly" in result.headers["set-cookie"]
    assert result.json()["email"] == "ola@example.org"
    assert client.get("/api/session").json() == result.json()
    assert "password" not in result.text
    assert client.post("/api/register", json=REG).status_code == 409
    assert client.put("/api/me", json=PROFILE).json()["skills"] == {"python": 4, "sql": 2}
    for change in (
        {"skills": {"SQL": 6}},
        {"availability": ["8-3"]},
        {"secondary_role": "Backend"},
        {"year": 9},
        {"github_url": "https://example.org"},
    ):
        assert client.put("/api/me", json=PROFILE | change).status_code == 422
    updated = PROFILE | {"skills": {"Python": 5}}
    assert client.put("/api/me", json=updated).status_code == 200
    assert client.post("/api/logout").is_success
    assert client.get("/api/me").status_code == 401
    assert client.post("/api/login", json=REG | {"password": "wrongtest"}).status_code == 401
    assert client.post("/api/login", json=REG).is_success
    assert client.get("/api/me").json()["skills"] == {"python": 5}


def test_header(client):
    assert client.post("/api/logout", headers={"X-Squad": "0"}).status_code == 403


def test_language_suggestions(client, monkeypatch):
    import httpx

    async def repos(self, url, params):
        assert url == "https://api.github.com/users/student/repos"
        return httpx.Response(
            200,
            request=httpx.Request("GET", url),
            json=[
                {"language": "Rust", "fork": True},
                {"language": "SQL"},
                {"language": "Python"},
                {"language": "Python"},
                {"language": None},
            ],
        )

    monkeypatch.setattr(httpx.AsyncClient, "get", repos)
    path = "/api/github/languages"
    assert client.get(path, params={"login": "student"}).status_code == 401
    client.post("/api/register", json=REG)
    assert client.get(path, params={"login": "student"}).json() == ["python", "sql"]
    assert client.get(path, params={"login": "../student"}).status_code == 422


def test_empty_github_and_preserving_skills(client, monkeypatch):
    import httpx

    async def repos(self, url, params):
        return httpx.Response(200, request=httpx.Request("GET", url), json=[])

    monkeypatch.setattr(httpx.AsyncClient, "get", repos)
    client.post("/api/register", json=REG)
    data = {**PROFILE, "github_url": "https://github.com/student"}
    before = client.put("/api/me", json=data).json()["skills"]
    assert client.get("/api/github/languages?login=student").json() == []
    assert client.post("/api/logout").is_success
    assert client.post("/api/login", json=REG).json()["skills"] == before
