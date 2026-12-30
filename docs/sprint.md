# SquadFinder · przegląd MVP

## Sprint 1

Poniższa tabela wiąże zakres zmian z zadaniami. Stan realizacji w Jirze wymaga osobnego sprawdzenia.

| Zadanie | Materiał do przeglądu | Gałąź bazowa → gałąź zmian |
|---|---|---|
| [SCRUM-4](https://squadfinder-pz.atlassian.net/browse/SCRUM-4) | [Karta projektu](karta-projektu.md). Zatwierdzenie tematu wymaga odpowiedzi prowadzącego. | Dokument istnieje na `main` |
| [SCRUM-5](https://squadfinder-pz.atlassian.net/browse/SCRUM-5) | Compose, PostgreSQL, szkielet FastAPI i kontrola gotowości | `main` → `SCRUM-5-docker-fastapi` |
| [SCRUM-6](https://squadfinder-pz.atlassian.net/browse/SCRUM-6) | [ERD](erd.puml) i migracja siedmiu tabel | `SCRUM-5-docker-fastapi` → `SCRUM-6-model-danych` |
| [SCRUM-7](https://squadfinder-pz.atlassian.net/browse/SCRUM-7) | Sesja JWT, logowanie i aktualizacja umiejętności | `SCRUM-6-model-danych` → `SCRUM-7-profil-jwt` |
| [SCRUM-8](https://squadfinder-pz.atlassian.net/browse/SCRUM-8) | Wynik dopasowania i przypadki brzegowe | `SCRUM-7-profil-jwt` → `SCRUM-8-dopasowanie` |
| [SCRUM-9](https://squadfinder-pz.atlassian.net/browse/SCRUM-9) | Formularz profilu Next.js oraz eksport UI | `SCRUM-8-dopasowanie` → `SCRUM-9-onboarding` |

Pełne demo znajduje się na `feature/squadfinder-mvp`. Zmiany po SCRUM-9 obejmują rekrutację, interfejs tablicy, ranking, czat, integracje i testy. Do kodu wykorzystano OpenAI Codex. Zespół weryfikuje działanie, dokumentuje poprawki i zatwierdza zmiany w PR zgodnie z [zasadami](../CONTRIBUTING.md).

## Propozycja kolejnego sprintu

Każdy pakiet obejmuje dwa zadania za 5 i 3 punkty. Podział dotyczy planu weryfikacji. Faktyczny udział wynika z wykonanych zadań, testów, zmian i przeglądów.

| Etykieta | Proponowana osoba | Zakres | SP | Udział w planie |
|---|---|---|---:|---:|
| squad-qa-a | Andrii Drymchenko | Projekty i migracje | 8 | 25% |
| squad-qa-b | Volodymyr Baranovskyi | Rekrutacja i ranking | 8 | 25% |
| squad-qa-c | Denys Iliashov | Onboarding, urządzenia mobilne i GitHub | 8 | 25% |
| squad-qa-d | Yaroslav Zarichnyi | Czat i powiadomienia | 8 | 25% |

[Plik CSV](jira.csv) zawiera osiem nowych zadań. Przed importem do projektu SCRUM należy sprawdzić istniejące etykiety i tytuły, żeby uniknąć duplikatów. Ustaw kodowanie UTF-8 i separator przecinkowy. Przyporządkuj pola Summary, Issue Type, Description, Story Points i Labels do ich odpowiedników w projekcie. Wartość Task oznacza zadanie. Jeśli projekt używa pola Story point estimate, do niego przypisz Story Points. Każdy sam podejmuje zadania ze swojego pakietu.

Po weryfikacji należy dodać do zadania warunki testu, oczekiwany i uzyskany wynik oraz odnośnik do PR. Błędy wymagają opisu sposobu odtworzenia. Status Zrobione ustawiamy po akceptacji i scaleniu zmian.

## Publikacja gałęzi

W kopii roboczej z kompletem sześciu gałęzi polecenie `./Publish-GitHub.command --check` wyświetla ich ostatnie commity. Uruchomienie [Publish-GitHub.command](../Publish-GitHub.command) bez argumentów wysyła te gałęzie przez Git do `Zishwhwhw/SquadFinder` z bieżącego konta. Skrypt nie zmienia autorów ani gałęzi `main`. Do publikacji potrzebne są uprawnienia do repozytorium i plików GitHub Actions.
