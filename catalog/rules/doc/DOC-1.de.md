+++
id = "DOC-1"
revision = 2
title = "Prosa in einer Sprache, Code auf Englisch"
short = "Prosa in `{{prose_language}}`, Commits und Pull-Requests in `{{commit_language}}`; Code, Kommentare, Logs auf Englisch."
+++

## Rule

Schreib Prosa, etwa Dokumentation, READMEs und Agent-Dateien, in der Sprache `{{prose_language}}`
(ein BCP-47-Tag wie `en` oder `de`) und Commit-Nachrichten und die Texte von Pull- oder
Merge-Requests in `{{commit_language}}`; das ist die Sprache der Prosa, wenn das Handbuch nichts
anderes setzt. Schreib alles, was zum Code gehört, auf Englisch: Bezeichner, Kommentare, Testnamen,
Logs, die Namen von Code-Dateien und -Ordnern, URL-Pfade, Tabellen und Spalten. Seiten für Menschen
dürfen in der Sprache der Prosa heißen, in ASCII (DOC-8). Feste Wörter eines Formats bleiben, wie
sie sind, etwa `fix` in einer Commit-Nachricht.

Texte in einem Produkt, etwa in einer Oberfläche, auf einer Website oder in Briefen an Kunden,
folgen den eigenen Sprachregeln dieses Produkts. Ein Dokument, das bewusst in einer anderen Sprache
steht, nennt die `AGENTS.md`.

## Why

Eine Sprache für Prosa hält Suche, Links und Reviews einfach, und Menschen schreiben am besten in
der Sprache, in der sie denken und diskutieren. Code bleibt englisch, weil Bibliotheken, Werkzeuge
und Fehlermeldungen englisch sind und Bezeichner aus zwei Sprachen schwer zu lesen sind.

## Example

Eine Schule, deren Handbuch `prose_language` auf `de` setzt, schreibt das README ihres
Stundenplan-Exports auf Deutsch und die Seite dazu als `stundenplan-export.md`. Das Skript heißt
`export_timetable.py`, und die Commit-Nachricht lautet
`fix: leere Zeilen im Stundenplan-Export entfernen`; mit `commit_language = "en"` hieße sie
`fix: remove empty rows from the timetable export`.
