from datetime import date
from typing import Literal

from fastapi import APIRouter, BackgroundTasks, HTTPException, Request
from pydantic import BaseModel, ConfigDict, Field, field_validator
from sqlalchemy import or_, select, update
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from .auth import COOKIE, Current, Role, Tech, TimeSlot, public_profile, session_user
from .db import DB
from .matching import match
from .models import Application, Project, Slot, User
from .telegram import notify

router = APIRouter(prefix="/api")
Status = Literal["RECRUITING", "IN_PROGRESS", "COMPLETED"]


class SlotForm(BaseModel):
    role_name: Role
    required_skills: list[Tech] = Field(min_length=1, max_length=10)

    @field_validator("required_skills")
    @classmethod
    def normalize(cls, items):
        return list(dict.fromkeys(t.casefold() for t in items))


class ProjectInfo(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)
    title: str = Field(min_length=3, max_length=85)
    course_name: str = Field(min_length=2, max_length=80)
    description: str = Field(min_length=10, max_length=1300)
    deadline: date
    availability: list[TimeSlot] = Field(min_length=1, max_length=21)


class NewProject(ProjectInfo):
    slots: list[SlotForm] = Field(min_length=1, max_length=10)


class ProjectEdit(ProjectInfo):
    status: Status


def member(p: Project, user_id: int):
    return p.owner_id == user_id or any(s.assigned_user_id == user_id for s in p.slots)


def recruiting(p: Project):
    return (
        p.status == "RECRUITING"
        and p.deadline >= date.today()
        and any(not s.is_filled for s in p.slots)
    )


def require_owner(p: Project, user: User):
    if p.owner_id != user.id:
        raise HTTPException(403, "Tylko lider może zarządzać tym projektem")


def require_ready(user: User):
    if not user.primary_role:
        raise HTTPException(409, "Najpierw uzupełnij swój profil")


def get_project(db: Session, pid: int, lock=False):
    if lock:
        # Serialize decisions and status changes per team without locking the outer joins.
        db.scalar(select(Project.id).where(Project.id == pid).with_for_update())
    p = db.get(Project, pid)
    if not p:
        raise HTTPException(404, "Projekt nie istnieje")
    return p


def project_card(p: Project, user: User | None):
    joined = bool(user and member(p, user.id))
    slots = []
    for s in p.slots:
        slots.append(
            {
                "id": s.id,
                "role_name": s.role_name,
                "required_skills": s.required_skills,
                "member": s.member.name if s.member else None,
                "match": match(user, s)
                if user and user.primary_role and not joined and not s.is_filled
                else None,
            }
        )
    return {
        "id": p.id,
        "title": p.title,
        "description": p.description,
        "course_name": p.course_name,
        "deadline": p.deadline,
        "availability": p.availability,
        "status": p.status,
        "recruiting": recruiting(p),
        "owner": p.owner.name,
        "leader": bool(user and p.owner_id == user.id),
        "joined": joined,
        "slots": slots,
    }


@router.get("/board")
def board(request: Request, db: DB):
    user = session_user(db, request.cookies.get(COOKIE))
    projects = db.scalars(select(Project).order_by(Project.id.desc())).all()
    requests = []
    if user:
        rows = db.scalars(
            select(Application)
            .join(Slot)
            .join(Project)
            .where(or_(Project.owner_id == user.id, Application.user_id == user.id))
            .order_by(Application.id.desc())
        )
        for a in rows:
            requests.append(
                {
                    "id": a.id,
                    "slot_id": a.slot_id,
                    "user_id": a.user_id,
                    "name": a.user.name,
                    "kind": a.kind,
                    "status": a.status,
                    "message": a.message,
                    "candidate": public_profile(a.user) if a.user_id != user.id else None,
                }
            )
    return {"projects": [project_card(p, user) for p in projects], "requests": requests}


@router.post("/projects", status_code=201)
def create_project(data: NewProject, user: Current, db: DB):
    require_ready(user)
    if data.deadline < date.today():
        raise HTTPException(422, "Termin już minął")
    p = Project(
        owner=user,
        **data.model_dump(exclude={"slots"}),
        slots=[Slot(**slot.model_dump()) for slot in data.slots],
    )
    db.add(p)
    db.commit()
    return project_card(p, user)


@router.put("/projects/{pid}")
def edit_project(pid: int, data: ProjectEdit, user: Current, db: DB):
    p = get_project(db, pid, lock=True)
    require_owner(p, user)
    for k, v in data.model_dump().items():
        setattr(p, k, v)
    if not recruiting(p):
        db.execute(
            update(Application)
            .where(
                Application.slot_id.in_([s.id for s in p.slots]), Application.status == "PENDING"
            )
            .values(status="REJECTED")
        )
    db.commit()
    return project_card(p, user)


@router.delete("/projects/{pid}")
def delete_project(pid: int, user: Current, db: DB):
    p = get_project(db, pid, lock=True)
    require_owner(p, user)
    if any(s.is_filled for s in p.slots) or db.scalar(
        select(Application.id).join(Slot).where(Slot.project_id == pid)
    ):
        raise HTTPException(409, "Projekt ma zgłoszenia. Zakończ go, aby zachować historię.")
    db.delete(p)
    db.commit()
    return {"ok": True}


def get_slot(db: Session, sid: int):
    pid = db.scalar(select(Slot.project_id).where(Slot.id == sid))
    if pid is None:
        raise HTTPException(404, "Brak miejsca")
    p = get_project(db, pid, lock=True)
    slot = next(s for s in p.slots if s.id == sid)
    if not recruiting(p) or slot.is_filled:
        raise HTTPException(409, "Rekrutacja na to miejsce jest zamknięta")
    return slot


@router.get("/slots/{sid}/ranking")
def ranking(sid: int, user: Current, db: DB):
    s = get_slot(db, sid)
    require_owner(s.project, user)
    contacted = set(db.scalars(select(Application.user_id).where(Application.slot_id == s.id)))
    users = db.scalars(select(User).where(User.primary_role != "").order_by(User.id))
    rows = [
        {"candidate": public_profile(u), "match": match(u, s)}
        for u in users
        if u.id not in contacted and not member(s.project, u.id)
    ]
    return sorted(rows, key=lambda x: -x["match"].percent)[:20]


class ApplicationForm(BaseModel):
    candidate_id: int | None = None
    message: str = Field(default="", max_length=500)


@router.post("/slots/{sid}/requests", status_code=201)
def apply(sid: int, data: ApplicationForm, user: Current, db: DB, tasks: BackgroundTasks):
    slot = get_slot(db, sid)
    p = slot.project
    invite = data.candidate_id is not None
    if invite:
        require_owner(p, user)
        candidate = db.get(User, data.candidate_id)
        if not candidate:
            raise HTTPException(404, "Brak kandydata")
    else:
        candidate = user
    require_ready(candidate)
    if member(p, candidate.id):
        raise HTTPException(409, "Ta osoba należy już do zespołu")
    row = Application(
        slot_id=sid,
        user_id=candidate.id,
        kind="INVITE" if invite else "APPLY",
        message=data.message.strip(),
    )
    db.add(row)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(409, "Zgłoszenie lub zaproszenie już istnieje")
    receiver = candidate if invite else p.owner
    event = "Zaproszenie" if invite else "Zgłoszenie"
    tasks.add_task(notify, receiver.telegram_chat, f"{event} · {p.title} · {slot.role_name}")
    return {"id": row.id}


class Decision(BaseModel):
    accept: bool = Field(strict=True)


@router.post("/requests/{rid}/decision")
def decide(rid: int, data: Decision, user: Current, db: DB, tasks: BackgroundTasks):
    sid = db.scalar(select(Application.slot_id).where(Application.id == rid))
    if sid is None:
        raise HTTPException(404, "Brak zgłoszenia")
    slot = get_slot(db, sid)
    p = slot.project
    row = db.get(Application, rid)
    target = p.owner_id if row.kind == "APPLY" else row.user_id
    if target != user.id:
        raise HTTPException(403, "Tylko odbiorca może odpowiedzieć")
    if row.status != "PENDING":
        raise HTTPException(409, "Decyzja już zapadła")
    try:
        changed = db.execute(
            update(Application)
            .where(Application.id == rid, Application.status == "PENDING")
            .values(status="ACCEPTED" if data.accept else "REJECTED")
        )
        if changed.rowcount != 1:
            raise HTTPException(409, "Decyzja już zapadła")
        if data.accept:
            assigned = db.execute(
                update(Slot)
                .where(Slot.id == sid, Slot.assigned_user_id.is_(None))
                .values(assigned_user_id=row.user_id)
            )
            if assigned.rowcount != 1:
                raise HTTPException(409, "Miejsce zostało zajęte")
            db.execute(
                update(Application)
                .where(
                    Application.status == "PENDING",
                    Application.slot_id.in_([s.id for s in p.slots]),
                    or_(Application.slot_id == sid, Application.user_id == row.user_id),
                )
                .values(status="REJECTED")
            )
            if all(s.is_filled for s in p.slots):
                p.status = "IN_PROGRESS"
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(409, "Ta osoba należy już do zespołu")
    receiver = row.user if row.kind == "APPLY" else p.owner
    decision = "Zaakceptowano" if data.accept else "Odrzucono"
    tasks.add_task(notify, receiver.telegram_chat, f"{decision} · {p.title} · {slot.role_name}")
    return {"status": row.status}
