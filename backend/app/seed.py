"""Jawnie włączane przykłady na potrzeby demonstracji lokalnej."""

from datetime import date, timedelta

from sqlalchemy import select

from .auth import Profile, hash_password, save_profile
from .db import SessionLocal
from .models import Project, Slot, User

PEOPLE = [
    ("Maja Krawiec", "Frontend", "react,typescript"),
    ("Jan Nowak", "Backend", "python,fastapi"),
    ("Olga Lis", "UI/UX", "figma,research"),
    ("Emil Zając", "Data Science", "python,pandas"),
    ("Laura Polak", "Mobile", "kotlin,firebase"),
    ("Filip Wrona", "QA", "playwright,typescript"),
]
PROJECTS = [
    (
        "CampusGo",
        "Aplikacje mobilne",
        "Interaktywna mapa uczelni z trasami dostępnymi dla osób na wózkach.",
        [("Mobile", "kotlin,firebase"), ("UI/UX", "figma,research")],
    ),
    (
        "Notatnik AI",
        "Uczenie maszynowe",
        "Zamieniamy notatki z wykładów w fiszki i krótkie quizy do powtórek.",
        [("Frontend", "react,typescript"), ("Data Science", "python,pandas")],
    ),
    (
        "Wymiennik",
        "Projekt zespołowy",
        "Studencka giełda podręczników. Dodaj książkę i umów odbiór na kampusie.",
        [("Backend", "fastapi,python"), ("QA", "playwright,typescript")],
    ),
    (
        "Zielony indeks",
        "Analiza danych",
        "Porównujemy jakość powietrza przy akademikach na podstawie otwartych danych.",
        [("Frontend", "react,d3"), ("Backend", "python,postgresql")],
    ),
    (
        "Puls miasta",
        "Hackathon",
        "Zbieramy koncerty, warsztaty i spotkania kół naukowych na jednej osi czasu.",
        [("UI/UX", "figma"), ("DevOps", "docker,aws")],
    ),
    (
        "LabLink",
        "Inżynieria oprogramowania",
        "Rezerwacja sprzętu laboratoryjnego z kolejką oczekujących i przypomnieniami.",
        [("Fullstack", "react,python"), ("Backend", "python,fastapi")],
    ),
]


def seed():
    with SessionLocal() as db:
        if db.scalar(select(User.id).limit(1)) is not None:
            return False
        for index, (name, role, tech) in enumerate(PEOPLE):
            u = User(
                name=name,
                email=f"demo{index + 1}@example.org",
                password_hash=hash_password("SquadDemo!"),
            )
            db.add(u)
            availability = ["1-3", "3-3", f"{index + 1}-2"]
            save_profile(
                u,
                Profile(
                    name=name,
                    field="Informatyka",
                    year=2,
                    primary_role=role,
                    skills={s: 4 for s in tech.split(",")},
                    availability=availability,
                ),
                db,
            )
            title, course, description, slots = PROJECTS[index]
            db.add(
                Project(
                    owner=u,
                    title=title,
                    course_name=course,
                    description=description,
                    deadline=date.today() + timedelta(days=10 + index * 4),
                    availability=availability,
                    slots=[
                        Slot(role_name=r, required_skills=stack.split(",")) for r, stack in slots
                    ],
                )
            )
        db.commit()
        return True


if __name__ == "__main__":
    print("Dodano dane demonstracyjne." if seed() else "Baza zawiera konta. Pomijam import.")
