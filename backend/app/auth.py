import hashlib
import hmac
import os
import secrets
from datetime import UTC, datetime, timedelta
from typing import Annotated, Literal

import jwt
from fastapi import APIRouter, Depends, HTTPException, Request, Response
from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    StringConstraints,
    field_validator,
    model_validator,
)
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from .db import DB
from .models import Skill, User, UserSkill

router = APIRouter(prefix="/api")
COOKIE = "squad_session"
SECRET = os.getenv("JWT_SECRET") or secrets.token_hex(32)
if len(SECRET.encode()) < 32:
    raise RuntimeError("JWT_SECRET wymaga co najmniej 32 bajtów")
HOURS = 12

Role = Literal[
    "Frontend", "Backend", "UI/UX", "QA", "Mobile", "DevOps", "Data Science", "Fullstack"
]
Name = Annotated[str, StringConstraints(strip_whitespace=True, min_length=2, max_length=70)]
Tech = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=32)]
TimeSlot = Annotated[str, StringConstraints(pattern="^[1-7]-[1-3]$")]


class Credentials(BaseModel):
    email: str = Field(max_length=254, pattern=r"^[^\s@]+@[^\s@]+\.[^\s@]+$")
    password: str = Field(min_length=8, max_length=128)

    @field_validator("email", mode="before")
    @classmethod
    def normalize_email(cls, value):
        return value.strip().lower() if isinstance(value, str) else value


class Registration(Credentials):
    name: Name


class Profile(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")
    name: Name
    field: str = Field(min_length=2, max_length=80)
    year: int = Field(ge=1, le=7)
    primary_role: Role
    secondary_role: Role | Literal[""] = ""
    availability: list[TimeSlot] = Field(min_length=1, max_length=21)
    skills: dict[Tech, Annotated[int, Field(ge=1, le=5, strict=True)]] = Field(
        min_length=1, max_length=24
    )
    github_url: str = Field(default="", pattern=r"^(https://github\.com/[a-zA-Z0-9-]{1,39}/?)?$")
    telegram_handle: str = Field(default="", pattern=r"^(@[a-zA-Z0-9_]{5,32})?$")
    bio: str = Field(default="", max_length=500)

    @model_validator(mode="after")
    def unique_fields(self):
        if self.primary_role == self.secondary_role:
            raise ValueError("Wybierz dwie różne role")
        if len(set(map(str.casefold, self.skills))) != len(self.skills):
            raise ValueError("Powtórzona technologia")
        self.availability = sorted(set(self.availability))
        return self


def derive(password: str, salt: bytes):
    return hashlib.scrypt(
        password.encode(), salt=salt, n=2**15, r=8, p=3, maxmem=64 * 1024**2
    ).hex()


def hash_password(password: str):
    salt = secrets.token_bytes(16)
    return salt.hex() + "." + derive(password, salt)


def valid(password: str, stored: str):
    salt, expected = stored.split(".")
    return hmac.compare_digest(derive(password, bytes.fromhex(salt)), expected)


def session_user(db: Session, token: str | None):
    if not token:
        return None
    try:
        payload = jwt.decode(
            token, SECRET, algorithms=["HS256"], options={"require": ["exp", "sub"]}
        )
        return db.get(User, int(payload["sub"]))
    except (jwt.InvalidTokenError, ValueError):
        return None


def me(request: Request, db: DB) -> User:
    user = session_user(db, request.cookies.get(COOKIE))
    if user is None:
        raise HTTPException(401, "Zaloguj się ponownie")
    return user


Current = Annotated[User, Depends(me)]


def public_profile(user: User):
    return {
        "id": user.id,
        "name": user.name,
        "field": user.field,
        "year": user.year,
        "bio": user.bio,
        "primary_role": user.primary_role,
        "secondary_role": user.secondary_role,
        "availability": user.availability,
        "github_url": user.github_url,
        "skills": {s.skill.name: s.level for s in user.skills},
    }


@router.get("/me")
def profile(user: Current):
    return {
        **public_profile(user),
        "email": user.email,
        "telegram_handle": user.telegram_handle,
        "telegram_connected": bool(user.telegram_chat),
    }


@router.get("/session")
def current_session(request: Request, db: DB):
    user = session_user(db, request.cookies.get(COOKIE))
    return profile(user) if user else None


def sign_in(user: User, response: Response):
    exp = datetime.now(UTC) + timedelta(hours=HOURS)
    token = jwt.encode({"sub": str(user.id), "exp": exp}, SECRET, algorithm="HS256")
    response.set_cookie(
        COOKIE,
        token,
        max_age=3600 * HOURS,
        httponly=True,
        samesite="strict",
        secure=os.getenv("SECURE_COOKIE") == "1",
    )
    return profile(user)


@router.post("/register", status_code=201)
def register(data: Registration, response: Response, db: DB):
    user = User(name=data.name, email=data.email, password_hash=hash_password(data.password))
    db.add(user)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(409, "Konto z takim adresem już istnieje")
    return sign_in(user, response)


@router.post("/login")
def login(data: Credentials, response: Response, db: DB):
    user = db.scalar(select(User).where(User.email == data.email))
    if not user or not valid(data.password, user.password_hash):
        raise HTTPException(401, "Niepoprawny e-mail lub hasło")
    return sign_in(user, response)


@router.post("/logout")
def logout(response: Response):
    response.delete_cookie(COOKIE)
    return {"ok": True}


def save_profile(user: User, data: Profile, db: Session):
    for key, value in data.model_dump(exclude={"skills"}).items():
        setattr(user, key, value)
    user.skills.clear()
    db.flush()
    for name, level in data.skills.items():
        name = name.casefold()
        skill = db.scalar(select(Skill).where(Skill.name == name))
        if not skill:
            skill = Skill(name=name)
            db.add(skill)
        user.skills.append(UserSkill(skill=skill, level=level))


@router.put("/me")
def edit_profile(data: Profile, user: Current, db: DB):
    try:
        save_profile(user, data, db)
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(409, "Lista technologii uległa zmianie. Spróbuj ponownie")
    return profile(user)
