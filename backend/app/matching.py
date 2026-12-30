"""Dopasowanie do jednego wolnego miejsca, z rozbiciem na składniki."""

from collections.abc import Iterable
from dataclasses import dataclass

from .models import Slot, User


@dataclass(frozen=True)
class Match:
    percent: int
    stack: float
    role: float
    time: float


def compatibility(
    skills: Iterable[str],
    required: Iterable[str],
    primary: str,
    secondary: str,
    role: str,
    available: Iterable[str],
    team: Iterable[str],
) -> Match:
    actual = {s.strip().casefold() for s in skills}
    expected = {s.strip().casefold() for s in required}
    team_times = set(team)
    stack = len(actual & expected) / max(1, len(actual | expected))
    role_fit = 1.0 if primary == role else 0.5 if secondary == role else 0.0
    time = len(team_times.intersection(available)) / max(1, len(team_times))
    return Match(round(50 * stack + 30 * role_fit + 20 * time), stack, role_fit, time)


def match(user: User, slot: Slot) -> Match:
    return compatibility(
        [s.skill.name for s in user.skills],
        slot.required_skills,
        user.primary_role,
        user.secondary_role,
        slot.role_name,
        user.availability,
        slot.project.availability,
    )
