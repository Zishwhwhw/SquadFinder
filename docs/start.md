# Jak sprawdzić swój moduł

1. Zaloguj się do własnego konta GitHub i przyjmij [zaproszenie do SquadFinder](https://github.com/Zishwhwhw/SquadFinder/invitations), jeśli jeszcze czeka.
2. Otwórz [Codespaces na gałęzi MVP](https://codespaces.new/Zishwhwhw/SquadFinder/tree/feature/squadfinder-mvp). Sprawdź nazwę gałęzi `feature/squadfinder-mvp` i wybierz **Create codespace**. Możesz też użyć lokalnego klonu tej gałęzi, Pythona 3.12 i GitHub CLI zalogowanego przez `gh auth login`.
3. W terminalu w katalogu repozytorium wykonaj tylko polecenie odpowiadające Twojemu kontu.

| Osoba | Zadania | Polecenie |
|---|---|---|
| Andrii | [SCRUM-10](https://squadfinder-pz.atlassian.net/browse/SCRUM-10), [SCRUM-11](https://squadfinder-pz.atlassian.net/browse/SCRUM-11) | Gotowe do przeglądu w [PR 8](https://github.com/Zishwhwhw/SquadFinder/pull/8) i [PR 9](https://github.com/Zishwhwhw/SquadFinder/pull/9) |
| Volodymyr | [SCRUM-12](https://squadfinder-pz.atlassian.net/browse/SCRUM-12), [SCRUM-13](https://squadfinder-pz.atlassian.net/browse/SCRUM-13) | `python3 scripts/review.py VolodymyrBaranovskyi --publish` |
| Denys | [SCRUM-14](https://squadfinder-pz.atlassian.net/browse/SCRUM-14), [SCRUM-15](https://squadfinder-pz.atlassian.net/browse/SCRUM-15) | `python3 scripts/review.py hzBilyash --publish` |
| Yaroslav | [SCRUM-16](https://squadfinder-pz.atlassian.net/browse/SCRUM-16), [SCRUM-17](https://squadfinder-pz.atlassian.net/browse/SCRUM-17) | `python3 scripts/review.py ZarichniyYaroslav --publish` |

Skrypt uruchamia testy w osobnym środowisku Python i na tymczasowej bazie SQLite. Opcja `--publish` publikuje po powodzeniu tylko raport automatyczny na nowej gałęzi i tworzy PR do MVP. Bez tej opcji uruchamiasz testy lokalnie. Sprawdź adres PR w terminalu i zatrzymaj Codespace po pracy.

Testy nie zamykają zadań w Jirze. Dołącz wyniki własnych prób opisanych w [planie](sprint.md). W sprawach związanych z dostępem zobacz [pomoc GitHub](https://docs.github.com/en/codespaces/troubleshooting/troubleshooting-authentication-to-a-repository).
