# Karta projektu — SquadFinder

**Tytuł:** SquadFinder — Platforma do budowania zespołów projektowych i grup studenckich z inteligentnym dopasowaniem kompetencji.

**Przedmiot:** Projekt Zespołowy

## Opis

Aplikacja webowa wspierająca studentów w tworzeniu zbalansowanych zespołów do projektów akademickich,
hackathonów oraz wspólnej nauki. System pozwala użytkownikom określić swój stos technologiczny
(np. Backend, Frontend, QA, UI/UX), poziom zaawansowania oraz dostępność czasową. Algorytm rekomendacji
(Matching Engine) analizuje brakujące role w zespole i proponuje kandydatów o komplementarnych
umiejętnościach, integrując komunikację poprzez WebSockets oraz powiadomienia Telegram.

## Algorytm dopasowania (Weighted Compatibility Score)

```
Score = w1 · S_stack + w2 · S_role + w3 · S_time
```

| Składnik | Zakres | Znaczenie |
|---|---|---|
| `S_stack` | [0, 1] | zgodność technologii kandydata z wymaganiami slotu (współczynnik Jaccarda) |
| `S_role` | {0; 0,5; 1} | 1 — rola główna = rola slotu, 0,5 — rola dodatkowa, 0 — brak |
| `S_time` | [0, 1] | część wspólna wolnych slotów czasowych kandydata i zespołu |

Wagi startowe: `w1 = 0,5`, `w2 = 0,3`, `w3 = 0,2`. Wynik prezentowany jako procent dopasowania (np. 92% Match).

## Model danych (PostgreSQL)

| Tabela | Najważniejsze kolumny |
|---|---|
| `users` | id, name, email, year, github_url, telegram_handle, bio |
| `skills` | id, name, category |
| `user_skills` | user_id, skill_id, level (1–5) |
| `projects` | id, title, description, course_name, status (RECRUITING / IN_PROGRESS / COMPLETED), owner_id |
| `project_slots` | id, project_id, role_name, required_skills, assigned_user_id, is_filled |
| `applications` | id, slot_id, user_id, status (PENDING / ACCEPTED / REJECTED), message |
| `messages` | id, project_id, sender_id, text, created_at |

## Obszary pracy

Wszyscy członkowie zespołu pracują jako Fullstack i biorą zadania z każdego obszaru.

| Rola | Zakres | Technologie |
|---|---|---|
| Backend Core & Auth | projekt bazy, rejestracja / JWT, profile, CRUD umiejętności i projektów, GitHub API | FastAPI, PostgreSQL, Docker |
| Matching Engine & Real-time / Bot | algorytm Score, zgłoszenia i zaproszenia, czat WebSockets, bot Telegram | FastAPI WebSockets, aiogram |
| Frontend (UI/UX) | onboarding (tagi stosu), tablica projektów z filtrami, dashboard zespołu, czat | Next.js, TypeScript, Tailwind |
| QA / DevOps | testy jednostkowe i integracyjne, docker-compose, dane testowe (seed), diagramy UML | pytest, Docker Compose, Swagger, PlantUML |
