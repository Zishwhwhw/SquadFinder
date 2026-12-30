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

## Uruchomienie

Całość znajduje się na gałęzi `feature/squadfinder-mvp`. Interfejs i API działają pod jednym adresem.

### Demo na macOS

Otwórz [Demo.command](Demo.command) albo uruchom `./Demo.command` z katalogu projektu. Wymagane są Python 3.12 oraz Node.js 24 z npm. Przy pierwszej instalacji zależności potrzebny jest internet. Skrypt tworzy lokalną bazę SQLite w `.local/demo.sqlite3`, poza repozytorium Git. Dane testowe dodaje wyłącznie do pustej bazy.

Otwórz [aplikację](http://127.0.0.1:8000) i zaloguj się jako `demo1@example.org` z hasłem `SquadDemo!`. [Scenariusz na dwóch kontach](docs/demo.md) prowadzi od pierwszego zgłoszenia do czatu. Serwer kończy pracę po Ctrl+C. Polecenie `./Demo.command --check` sprawdza eksport UI i sesję bez zajmowania portu.

### PostgreSQL 16 i Docker Compose

```bash
docker compose up --build --wait
```

Otwórz [SquadFinder](http://127.0.0.1:8000) lub [Swagger UI](http://127.0.0.1:8000/docs). API stosuje migracje Alembic przed uruchomieniem. Baza pozostaje w wolumenie po `docker compose down`. Tylko na lokalnej, pustej bazie demonstracyjnej można dodać przykłady poleceniem `docker compose exec api python -m app.seed`.

Własne ustawienia wprowadź w pliku `.env` według [.env.example](.env.example). Domyślna konfiguracja jest przeznaczona do pracy lokalnej. Przy pustym JWT_SECRET restart API kończy sesje. Dla wdrożenia ustaw silne hasło bazy złożone ze znaków bezpiecznych w adresie URL, trwały losowy sekret JWT i `SECURE_COOKIE=1` za HTTPS. Używaj jednego procesu API.

### Powiadomienia Telegram

Opcjonalnie skonfiguruj `TELEGRAM_BOT`, `TELEGRAM_TOKEN` i losowy `TELEGRAM_SECRET`. Dla własnego bota zarejestruj webhook pod publicznym adresem HTTPS z końcówką `/api/telegram/webhook`, przekazując `TELEGRAM_SECRET` jako `secret_token`. W profilu kliknij „Połącz powiadomienia Telegram” i uruchom bota z jednorazowego linku w ciągu 5 minut. Sam wpis w polu Telegram nie włącza powiadomień. Lokalny skrypt demonstracyjny wyłącza komunikację z botem.

## Stos i funkcje

- FastAPI, SQLAlchemy, Alembic, PostgreSQL, PyJWT i hasła przetwarzane przez scrypt.
- React, Next.js, TypeScript, CSS i ikony Lucide. Widok mobilny oraz polski interfejs.
- Profil studenta, poziomy kompetencji, dwie role, dostępność i import języków GitHub.
- Tablica z wyszukiwaniem, filtrami ról i sortowaniem. Tworzenie, edycja i zamykanie projektów.
- Zgłoszenia i zaproszenia, ranking kandydatów z rozbiciem wyniku, prywatny czat WebSocket i powiadomienia Telegram przez HTTP.

[Karta projektu](docs/karta-projektu.md) · [Diagram ERD](docs/erd.puml) · [Plan sprintu](docs/sprint.md) · [Zadania CSV](docs/jira.csv)

## Testy

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r backend/requirements-dev.txt
(cd backend && python -m pytest -q && ruff check app tests)
(cd frontend && npm install && npm run build)
```

Testy API tworzą oddzielną tymczasową bazę SQLite. [GitHub Actions](.github/workflows/checks.yml) dodatkowo buduje pełny obraz, uruchamia PostgreSQL i sprawdza w Chromium zgłoszenie, akceptację i wymianę wiadomości.

## Zarządzanie projektem

- **Jira:** https://squadfinder-pz.atlassian.net — przestrzeń *SquadFinder*, sprinty 2-tygodniowe.
- Zasady pracy z repozytorium: [CONTRIBUTING.md](CONTRIBUTING.md).

## Struktura repozytorium

```
backend/    API (FastAPI), modele, Matching Engine, bot Telegram
frontend/   aplikacja Next.js
docs/       karta projektu, diagramy UML/ERD, raporty
```
