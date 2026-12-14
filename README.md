# SquadFinder

**Platforma do budowania zespołów projektowych i grup studenckich z inteligentnym dopasowaniem kompetencji.**

Projekt realizowany w ramach przedmiotu **Projekt Zespołowy**.

## Opis projektu

Aplikacja webowa wspierająca studentów w tworzeniu zbalansowanych zespołów do projektów akademickich,
hackathonów oraz wspólnej nauki. Użytkownik określa swój stos technologiczny (Backend, Frontend, QA, UI/UX),
poziom zaawansowania oraz dostępność czasową. Algorytm rekomendacji (Matching Engine) analizuje brakujące
role w zespole i proponuje kandydatów o komplementarnych umiejętnościach. Komunikacja odbywa się przez
WebSockets oraz powiadomienia Telegram.

## Zespół

| Osoba | GitHub | Rola |
|---|---|---|
| Andrii Drymchenko | [@Zishwhwhw](https://github.com/Zishwhwhw) | Fullstack |
| Volodymyr Baranovskyi | [@VolodymyrBaranovskyi](https://github.com/VolodymyrBaranovskyi) | Fullstack |
| Denys Iliashov | [@hzBilyash](https://github.com/hzBilyash) | Fullstack |
| Yaroslav Zarichnyi | [@ZarichniyYaroslav](https://github.com/ZarichniyYaroslav) | Fullstack |

Wszyscy członkowie zespołu pracują jako Fullstack: każdy może wziąć dowolne zadanie z bieżącego sprintu.
Zadanie bierze się, przypisując je sobie w Jirze i przesuwając do statusu **W toku**.

Obszary pracy: Backend Core & Auth · Matching Engine & Real-time / Bot · Frontend (UI/UX) · QA / DevOps.

## Stos technologiczny (propozycja)

- **Backend:** Python 3.12, FastAPI, SQLAlchemy, Alembic, JWT
- **Baza danych:** PostgreSQL 16
- **Frontend:** React (Next.js), TypeScript, Tailwind CSS
- **Real-time:** WebSockets (FastAPI), Telegram Bot API (aiogram)
- **Testy i DevOps:** pytest, Docker Compose, Swagger/OpenAPI, PlantUML

## Zakres MVP

1. Profil studenta (Skill Matrix) — kierunek, rok, GitHub/Telegram, technologie z poziomem, rola główna i dodatkowa, sloty czasowe.
2. Tablica projektów i grup — karta projektu, przedmiot, termin, sloty ról (zajęte / otwarte).
3. Zgłoszenia i zaproszenia — „One-click Apply”, akceptacja / odrzucenie przez lidera.
4. Smart Matching Engine — ranking kandydatów wg % dopasowania.
5. Czat zespołu (WebSockets) i powiadomienia Telegram.
6. (opcjonalnie) Import języków z publicznego GitHub API.

Szczegóły: [docs/karta-projektu.md](docs/karta-projektu.md).

## Zarządzanie projektem

- **Jira:** https://squadfinder-pz.atlassian.net — przestrzeń *SquadFinder*, sprinty 2-tygodniowe.
- Zasady pracy z repozytorium: [CONTRIBUTING.md](CONTRIBUTING.md).

## Struktura repozytorium

```
backend/    API (FastAPI), modele, Matching Engine, bot Telegram
frontend/   aplikacja Next.js
docs/       karta projektu, diagramy UML/ERD, raporty
```
