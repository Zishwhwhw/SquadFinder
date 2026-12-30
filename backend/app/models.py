from datetime import date, datetime, timezone

from sqlalchemy import JSON, CheckConstraint, ForeignKey, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .db import Base


class User(Base):
    __tablename__ = "users"
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str]
    email: Mapped[str] = mapped_column(unique=True)
    password_hash: Mapped[str]
    field: Mapped[str] = mapped_column(default="")
    year: Mapped[int] = mapped_column(default=1)
    github_url: Mapped[str] = mapped_column(default="")
    telegram_handle: Mapped[str] = mapped_column(default="")
    telegram_chat: Mapped[str | None] = mapped_column(unique=True)
    bio: Mapped[str] = mapped_column(default="")
    primary_role: Mapped[str] = mapped_column(default="")
    secondary_role: Mapped[str] = mapped_column(default="")
    availability: Mapped[list[str]] = mapped_column(JSON, default=list)
    skills: Mapped[list["UserSkill"]] = relationship(cascade="all, delete-orphan", lazy="selectin")


class Skill(Base):
    __tablename__ = "skills"
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(unique=True)
    category: Mapped[str] = mapped_column(default="Technologia")


class UserSkill(Base):
    __tablename__ = "user_skills"
    __table_args__ = (CheckConstraint("level BETWEEN 1 AND 5"),)
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), primary_key=True
    )
    skill_id: Mapped[int] = mapped_column(ForeignKey("skills.id"), primary_key=True)
    level: Mapped[int]
    skill: Mapped[Skill] = relationship(lazy="joined")


class Project(Base):
    __tablename__ = "projects"
    __table_args__ = (CheckConstraint("status IN ('RECRUITING','IN_PROGRESS','COMPLETED')"),)
    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str]
    description: Mapped[str]
    course_name: Mapped[str]
    deadline: Mapped[date]
    status: Mapped[str] = mapped_column(default="RECRUITING")
    owner_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    owner: Mapped[User] = relationship(lazy="joined")
    availability: Mapped[list[str]] = mapped_column(JSON)
    slots: Mapped[list["Slot"]] = relationship(
        cascade="all, delete-orphan", lazy="selectin", order_by="Slot.id"
    )


class Slot(Base):
    __tablename__ = "project_slots"
    __table_args__ = (UniqueConstraint("project_id", "assigned_user_id"),)
    id: Mapped[int] = mapped_column(primary_key=True)
    project_id: Mapped[int] = mapped_column(
        ForeignKey("projects.id", ondelete="CASCADE"), index=True
    )
    project: Mapped[Project] = relationship(back_populates="slots")
    role_name: Mapped[str]
    required_skills: Mapped[list[str]] = mapped_column(JSON)
    assigned_user_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"))
    member: Mapped[User | None] = relationship(lazy="joined")

    @property
    def is_filled(self):
        return self.assigned_user_id is not None


class Application(Base):
    __tablename__ = "applications"
    __table_args__ = (
        UniqueConstraint("slot_id", "user_id"),
        CheckConstraint("status IN ('PENDING','ACCEPTED','REJECTED')"),
        CheckConstraint("kind IN ('APPLY','INVITE')"),
    )
    id: Mapped[int] = mapped_column(primary_key=True)
    slot_id: Mapped[int] = mapped_column(
        ForeignKey("project_slots.id", ondelete="CASCADE"), index=True
    )
    slot: Mapped[Slot] = relationship()
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    user: Mapped[User] = relationship(lazy="joined")
    status: Mapped[str] = mapped_column(default="PENDING")
    kind: Mapped[str]
    message: Mapped[str] = mapped_column(default="")


class Message(Base):
    __tablename__ = "messages"
    id: Mapped[int] = mapped_column(primary_key=True)
    project_id: Mapped[int] = mapped_column(
        ForeignKey("projects.id", ondelete="CASCADE"), index=True
    )
    sender_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    sender: Mapped[User] = relationship(lazy="joined")
    text: Mapped[str]
    created_at: Mapped[datetime] = mapped_column(
        default=lambda: datetime.now(timezone.utc).replace(tzinfo=None)
    )
