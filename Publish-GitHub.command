#!/bin/bash
# Wysyła wyłącznie sześć gałęzi projektu. Nie scala zmian i nie przepisuje historii.
set -euo pipefail
cd "$(dirname "$0")"
case "$(git remote get-url --push origin)" in
  https://github.com/Zishwhwhw/SquadFinder.git|git@github.com:Zishwhwhw/SquadFinder.git) ;;
  *) echo "Sprawdź adres origin. Oczekiwano Zishwhwhw/SquadFinder."; exit 1 ;;
esac
branches=(
  SCRUM-5-docker-fastapi SCRUM-6-model-danych SCRUM-7-profil-jwt
  SCRUM-8-dopasowanie SCRUM-9-onboarding feature/squadfinder-mvp
)
for branch in "${branches[@]}"; do
  git show-ref --verify --quiet "refs/heads/$branch" || { echo "Brakuje gałęzi $branch"; exit 1; }
  git log -1 --format='%h %s' "$branch"
done
if [ "${1:-}" = "--check" ]; then exit 0; fi
echo "Wysyłanie do Zishwhwhw/SquadFinder. Gałąź main pozostaje bez zmian."
git push --atomic --set-upstream origin "${branches[@]}"
echo "https://github.com/Zishwhwhw/SquadFinder/tree/feature/squadfinder-mvp"
