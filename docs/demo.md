# Prezentacja projektu

## Przebieg na dwóch kontach

1. Uruchom demonstrację i otwórz stronę w dwóch oddzielnych profilach przeglądarki. Jedno okno może być prywatne. Każde konto demonstracyjne ma hasło `SquadDemo!`.
2. W pierwszym oknie zaloguj się jako `demo1@example.org` (Maja). W profilu sprawdź React i TypeScript. Wyszukaj „Notatnik AI” i zgłoś się na Frontend.
3. W drugim oknie zaloguj się jako `demo2@example.org` (Jan). Otwórz „Moje zespoły” i „Notatnik AI”. Sprawdź profil kandydatki, przyjmij zgłoszenie i wyślij wiadomość.
4. W pierwszym oknie zamknij szczegóły, odśwież listę i przejdź do „Moje zespoły”. Odpowiedz na czacie. Po ponownym otwarciu widoczna jest historia.
5. Jan może wybrać ranking dla miejsca Data Science i zaprosić Emila. Na koncie `demo4@example.org` otwórz „Zgłoszenia” i przyjmij zaproszenie. Gdy wszystkie miejsca są zajęte, projekt przechodzi do realizacji.

Dane przykładowe są fikcyjne. W świeżej bazie demonstracyjnej Maja ma dopasowanie 93% do miejsca Frontend w projekcie Jana. Technologie dają 50 punktów, rola 30, a dwa wspólne terminy z trzech dają 13,33. System zaokrągla sumę do liczby całkowitej.

## Jak działa rozwiązanie

- Serwis FastAPI obsługuje API, WebSocket i statyczny eksport Next.js pod tym samym adresem. JWT trafia do ciasteczka HttpOnly. Żądania zmieniające stan wymagają nagłówka `X-Squad: 1`. Webhook Telegrama wymaga osobnego sekretu.
- Współczynnik Jaccarda dzieli liczbę wspólnych technologii przez rozmiar ich sumy zbiorów. Rola główna daje 30 punktów, dodatkowa 15. Zgodność czasowa to część terminów zespołu dostępna dla kandydata. Poziomy 1–5 służą do oceny profilu przez lidera.
- W PostgreSQL decyzja blokuje wiersz projektu na czas transakcji. Po przyjęciu kandydata system zamyka inne zgłoszenia na to miejsce i pozostałe kandydatury tej osoby w tym projekcie. Unikalność pary projekt–uczestnik chroni przed podwójnym przydziałem.
- Uczestnik może otworzyć czat wyłącznie po dołączeniu do zespołu. Serwer zachowuje wiadomości w bazie i zwraca ostatnie 100 po połączeniu. Bieżące połączenia i kody parowania działają w jednym procesie API.
- W profilu można pobrać główne języki ze 100 ostatnio aktualizowanych publicznych repozytoriów GitHub. Pomijamy forki. Nowe technologie otrzymują wstępny poziom 1 do ręcznej korekty.
