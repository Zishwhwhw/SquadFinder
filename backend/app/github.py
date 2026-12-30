"""Podpowiedzi języków na podstawie publicznych repozytoriów użytkownika."""

from collections import Counter
from typing import Annotated

import httpx
from fastapi import APIRouter, HTTPException, Query

from .auth import Current

router = APIRouter(prefix="/api/github")


@router.get("/languages")
async def languages(user: Current, login: Annotated[str, Query(pattern=r"^[a-zA-Z0-9-]{1,39}$")]):
    try:
        async with httpx.AsyncClient(timeout=5) as client:
            response = await client.get(
                f"https://api.github.com/users/{login}/repos",
                params={"per_page": 100, "sort": "updated"},
            )
            if response.status_code == 404:
                raise HTTPException(404, "Nie znaleziono konta GitHub.")
            response.raise_for_status()
            repos = response.json()
    except (httpx.HTTPError, ValueError):
        raise HTTPException(502, "GitHub jest chwilowo niedostępny.")
    counts = Counter(
        r["language"].casefold() for r in repos if r.get("language") and not r.get("fork")
    )
    return [name for name, _ in counts.most_common(8)]
