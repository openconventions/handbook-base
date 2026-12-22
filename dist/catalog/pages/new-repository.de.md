+++
pack = "core"
+++

# Ein Repository anlegen

So beginnt ein neues Repository von {{organisation}}. Es auf der Plattform anzulegen und dort
Einstellungen zu ändern ist Sache derer, die die Plattform verwalten.

## Schritte

1. Leg Namen und Beschreibung fest (REPO-1, REPO-2). Es beginnt privat, solange keine Entscheidung
   etwas anderes sagt (REPO-3).
2. Leg den Ordner neben den anderen Repositorys an und ruf darin `git init` auf.
3. Kopier den Ordner `dist/` des Handbuch-Release `v{{release_version}}` unverändert nach
   `{{handbook_dir}}`.
4. Lass das Werkzeug des Handbuchs im neuen Ordner die ersten Dateien schreiben und die gemeinsamen
   verlinken. Die Art ist `code`, `docs`, `assets`, `data` oder `infra`, auch mehrere mit Komma:

   ```sh
   python3 {{handbook_dir}}tools/handbook.py init-repository . --kind docs --visibility private \
     --handbook-dir {{handbook_dir}} --licence "{{licence}}" --copyright "{{copyright}}"
   python3 {{handbook_dir}}tools/handbook.py apply .
   ```

   Braucht der Inhalt eine andere Lizenz oder einen anderen Inhaber, gib sie hier an. Ohne Python
   kopierst du `repository.toml` und `AGENTS.md` aus einem Nachbar-Repository und passt sie an.
5. Schreib das README: was das Repository ist und wie man loslegt (DOC-6). Ergänze in der
   `AGENTS.md`, was hier besonders ist, etwa Befehle und harte Grenzen.
6. Enthält es Code, richte vor der ersten Funktion die Werkzeuge und den einen Befehl ein, der alles
   prüft.
7. Prüf das Ergebnis: `python3 {{handbook_dir}}tools/handbook.py audit {{handbook_dir}} .`
8. Committe es, lass das Repository mit Beschreibung und Zugriffsrechten auf der Plattform anlegen
   und push es.

## Danach

Ein neues Handbuch-Release übernimmt das Repository wie jedes andere Update: die Kopie ersetzen,
`apply` und `audit` aufrufen und das Changelog des Release lesen.
