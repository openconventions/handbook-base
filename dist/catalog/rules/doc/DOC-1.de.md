+++
id = "DOC-1"
revision = 2
title = "Prosa in einer Sprache, Code auf Englisch"
short = "Prosa in `{{prose_language}}`, Commits und Pull-Requests in `{{commit_language}}`; Code, Kommentare, Logs auf Englisch."
+++

## Rule

Schreib Prosa in der Sprache `{{prose_language}}` (ein BCP-47-Tag wie `en` oder `de`):
Dokumentation, READMEs und Agent-Dateien. Schreib Commit-Nachrichten und die Texte von Pull- oder
Merge-Requests in der Sprache `{{commit_language}}`; das ist die Sprache der Prosa, wenn das
Handbuch `commit_language` nicht setzt (siehe GIT-1). Schreib alles, was zum Code gehört, auf
Englisch: Bezeichner, Kommentare, Testnamen,
Logs, die Namen von Code-Dateien und -Ordnern, URL-Pfade, Tabellen und Spalten. Seiten, die für
Menschen geschrieben sind, etwa die Seiten eines Handbuchs, dürfen in der Sprache der Prosa heißen,
in ASCII, wie DOC-8 es verlangt. Feste Wörter eines Formats bleiben, wie das Format sie festlegt,
etwa die Commit-Typen nach GIT-1.

Texte in einem Produkt, etwa in einer Oberfläche, auf einer Website oder in Briefen an Kunden,
folgen den eigenen Sprachregeln dieses Produkts. Ein Dokument, das bewusst in einer anderen
Sprache steht, etwa eine Anleitung für Mitglieder oder eine Spezifikation für einen Kunden, ist in
der `AGENTS.md` genannt.

## Why

Eine Sprache für Prosa hält Suche, Links und Reviews einfach, und Menschen schreiben am besten in
der Sprache, in der sie denken und diskutieren. Code bleibt englisch, weil Bibliotheken, Werkzeuge
und Fehlermeldungen englisch sind und Bezeichner aus zwei Sprachen schwer zu lesen sind.

## Example

Eine Schule, deren Handbuch `prose_language` auf `de` setzt, schreibt das README ihres
Stundenplan-Exports auf Deutsch. Das Skript heißt `export_timetable.py`, seine Funktion
`load_lessons()`, und die Commit-Nachricht lautet
`fix: leere Zeilen im Stundenplan-Export entfernen`. Die Handbuchseite dazu heißt
`stundenplan-export.md`. Die Stundenplan-Seite für Eltern folgt dem eigenen Leitfaden der Schule
für Texte. Example Co, dessen Handbuch `prose_language = "de"` und `commit_language = "en"` setzt,
schreibt seine READMEs auf Deutsch und die Commit-Nachricht
`fix: remove empty rows from the timetable export`.
