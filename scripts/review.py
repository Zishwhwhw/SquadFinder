"""Uruchom testy przydzielonego modułu i opcjonalnie opublikuj rzeczywisty wynik."""

import argparse
import base64
import json
import subprocess
import sys
import tempfile
import venv
from datetime import UTC, datetime
from pathlib import Path
from xml.etree import ElementTree

ROOT = Path(__file__).resolve().parents[1]
REPO = "Zishwhwhw/SquadFinder"
BASE = "feature/squadfinder-mvp"
PACKAGES = {
    "VolodymyrBaranovskyi": (
        12,
        "Rekrutacja i ranking",
        "recruitment or rejection or equal_candidates or weighted_score",
        "Osobno sprawdź równoczesne decyzje w PostgreSQL oraz ręczne wyliczenia wyniku.",
    ),
    "hzBilyash": (
        14,
        "Profil i import języków",
        "session_and_skill_matrix or language_suggestions or empty_github",
        "Sprawdź też obsługę klawiaturą przy 360 i 1280 px. Odpowiedzi GitHub w testach są symulowane.",
    ),
    "ZarichniyYaroslav": (
        16,
        "Czat i Telegram",
        "chat or history_window or telegram",
        "Sprawdź osobno bota testowego. Testy korzystają z lokalnego webhooka bez wysyłania wiadomości.",
    ),
}


def run(*args):
    return subprocess.check_output(args, cwd=ROOT, text=True).strip()


def api(path, method="GET", **data):
    command = ["gh", "api", "--hostname", "github.com", "-X", method, path]
    for key, value in data.items():
        command.extend(["-f", f"{key}={value}"])
    return json.loads(run(*command))


def test_suite(selection):
    with tempfile.TemporaryDirectory() as folder:
        env = Path(folder)
        venv.create(env, with_pip=True)
        py = env / ("Scripts/python.exe" if sys.platform == "win32" else "bin/python")
        subprocess.run(
            [
                py,
                "-m",
                "pip",
                "install",
                "-q",
                "--disable-pip-version-check",
                "-r",
                "backend/requirements-dev.txt",
            ],
            cwd=ROOT,
            check=True,
        )
        result = env / "report.xml"
        subprocess.run(
            [py, "-m", "pytest", "-q", "-k", selection, f"--junitxml={result}"],
            cwd=ROOT / "backend",
            check=True,
        )
        cases = ElementTree.parse(result).findall(".//testcase")
        if not cases or any(list(case) for case in cases):
            raise SystemExit("Brak pełnych wyników. Raportu nie opublikowano.")
        return [case.attrib["name"].split("[")[0] for case in cases]


def publish(login, sha, cases):
    n, title, _, note = PACKAGES[login]
    key = f"SCRUM-{n}"
    branch = f"{key}-raport-{sha[:8]}"
    path = f"docs/raporty/{branch}.md"
    repo = f"repos/{REPO}"
    existing = api(f"{repo}/pulls", state="all", head=f"Zishwhwhw:{branch}")
    if existing:
        print("PR już istnieje", existing[0]["html_url"])
        return
    if api(f"{repo}/branches/{BASE.replace('/', '%2F')}")["commit"]["sha"] != sha:
        raise SystemExit("Zmieniono bazę. Uruchom ponownie na aktualnej gałęzi MVP.")
    summary = "\n".join(
        f"- {name} × {cases.count(name)}" for name in sorted(set(cases))
    )
    when = datetime.now(UTC).isoformat(timespec="seconds")
    report = f"""# {key} · {title}

Testy automatyczne uruchomione przez konto @{login} · {when}

[Zadanie](https://squadfinder-pz.atlassian.net/browse/{key}) · [Badana wersja](https://github.com/{REPO}/commit/{sha})

Przeszło {len(cases)} przypadków w pytest na tymczasowej bazie SQLite.

{summary}

{note}

Raport wygenerował skrypt scripts/review.py. Obejmuje wyłącznie powyższe testy.
"""
    ref = f"refs/heads/{branch}"
    refs = api(f"{repo}/git/matching-refs/heads/{branch}")
    head = next((r["object"]["sha"] for r in refs if r["ref"] == ref), None)
    if not head:
        api(f"{repo}/git/refs", "POST", ref=ref, sha=sha)
    if not head or head == sha:
        api(
            f"{repo}/contents/{path}",
            "PUT",
            branch=branch,
            content=base64.b64encode(report.encode()).decode(),
            message=f"{key} Zapisz automatyczny raport z testów modułu",
        )
    else:
        diff = api(f"{repo}/compare/{sha}...{head}")
        if (
            diff["ahead_by"] != 1
            or diff["behind_by"]
            or [f["filename"] for f in diff["files"]] != [path]
            or diff["commits"][0]["author"]["login"] != login
        ):
            raise SystemExit("Gałąź ma już inne zmiany. Sprawdź ją w GitHub.")
    pr = api(
        f"{repo}/pulls",
        "POST",
        base=BASE,
        head=branch,
        title=f"{key} {title} · raport automatyczny",
        body=report,
    )
    print("PR", pr["html_url"])


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("account", choices=PACKAGES)
    parser.add_argument(
        "--publish", action="store_true", help="Wyślij raport i otwórz PR"
    )
    args = parser.parse_args()
    sha = run("git", "rev-parse", "HEAD")
    if args.publish:
        if api("user")["login"] != args.account:
            raise SystemExit(
                "Inne konto GitHub. Sprawdź swój pakiet i zalogowane konto."
            )
        if not api(f"repos/{REPO}")["permissions"]["push"]:
            raise SystemExit(
                "Przyjmij zaproszenie do repozytorium i otwórz nowy Codespace."
            )
        if run("git", "status", "--porcelain"):
            raise SystemExit(
                "W katalogu są lokalne zmiany. Użyj czystej kopii gałęzi MVP."
            )
    cases = test_suite(PACKAGES[args.account][2])
    if args.publish:
        if sha != run("git", "rev-parse", "HEAD") or run(
            "git", "status", "--porcelain"
        ):
            raise SystemExit("Zmieniono kod w trakcie testów. Uruchom je ponownie.")
        publish(args.account, sha, cases)


if __name__ == "__main__":
    main()
