+++
pack = "reference"
+++

# Ein Repository mit der Referenzumsetzung anlegen

Der kürzere Weg durch [Ein Repository anlegen](new-repository.md) mit vendir, Nix, GitHub und
Renovate. Schritte, die hier fehlen, bleiben gleich.

## Schritte

1. Vom Handbuch-Repository aus deklarierst du das neue, holst das Handbuch-Release und lieferst das
   Kit aus:

   ```sh
   git init ../<name>
   python3 {{handbook_dir}}tools/handbook.py init-repository ../<name> --kind code \
     --visibility private --source https://github.com/{{release_name}}.git \
     --ref v{{release_version}} --licence "{{licence}}" --copyright "{{copyright}}"
   (cd ../<name> && vendir sync)
   python3 {{handbook_dir}}tools/handbook.py apply ../<name>
   ```

2. Trag im neuen Repository seine Werkzeuge in `flake.nix` ein, dann `git add -A`, `nix flake lock`
   und `direnv allow`.
3. Schreib die echten Prüfungen in `scripts/check`. Bis dahin schlägt es absichtlich fehl, damit
   Renovate nichts ungeprüft mergt. Sind sie grün, committe alles, auch die `flake.lock`.
4. Wer die Plattform verwaltet, legt das Repository an, stellt ein, wie es mergt, schaltet die
   Abhängigkeitswarnungen ein, gibt der Renovate-App Zugriff und pusht:

   ```sh
   repo=<organisation>/<name>
   gh repo create "$repo" --private --source ../<name> --description "<beschreibung>"
   gh api -X PATCH "repos/$repo" -F allow_squash_merge=true -F allow_merge_commit=true \
     -F allow_rebase_merge=false -F delete_branch_on_merge=true \
     -f squash_merge_commit_title=PR_TITLE -f squash_merge_commit_message=PR_BODY \
     -f merge_commit_title=PR_TITLE -f merge_commit_message=PR_BODY
   gh api -X PUT "repos/$repo/vulnerability-alerts"
   git -C ../<name> push -u origin main
   ```

Renovate greift das Repository ohne Onboarding-PR auf, weil `renovate.json` schon da ist.

## Was du anpasst

| Datei | Anpassen |
| --- | --- |
| `README.md`, `AGENTS.md` | Zweck, Einstieg, Befehle, harte Grenzen |
| `flake.nix`, `scripts/check` | Werkzeuge und Prüfungen des Repositorys |
| `vendir.yml` | weitere Releases, etwa die Marke |
| `renovate.json` | nichts, außer das Repository steuert Live-Systeme, ohne von der Art `infra` zu sein: dann die Paketregel, die das automatische Mergen abschaltet (DEP-2) |
| `CLAUDE.md`, `.claude/settings.json`, `.github/workflows/check.yml` | meist nichts |
