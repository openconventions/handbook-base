+++
id = "DOC-9"
revision = 1
title = "Verweise auf Nachbar-Repositorys"
short = "Verweise auf Nachbar-Repositorys nutzen bestehende Pfade ab der Repository-Wurzel; Nachbarn werden nur gelesen."
+++

## Rule

Verweise auf ein Nachbar-Repository im Arbeitsordner (siehe REPO-1) in Fließtext und Code-Spans mit
einem Pfad relativ zur Wurzel des Repositorys, etwa `../website/docs/`, und in Markdown-Links mit
einem Pfad relativ zur Datei, wie Markdown es verlangt. Verweise auf einen Pfad, den es heute gibt.
Ziele, die oft umziehen, etwa einzelne Abschnitte, nennst du besser über eine stabile Kennung, etwa
eine Regel-ID, eine Entscheidungsnummer oder eine Abschnittsnummer, als über Datei und Zeile.

Nachbar-Repositorys liest du nur, wenn du einem solchen Verweis folgst; was dort falsch ist,
änderst du dort, nicht durch Umschreiben im verweisenden.

## Why

Zieht eine Datei um, läuft ein Verweis still ins Leere, und ein KI-Agent arbeitet dann ohne die
Quelle, auf die er sich verlassen soll. Weil die Klone eine Ordnerstruktur teilen (REPO-1),
funktioniert derselbe Pfad bei jedem, und eine feste Basis macht Verweise prüfbar.

## Example

Aus `docs/` des Repositorys `app` nennt der Text `../website/docs/events.md`, und der Link lautet
`[Termine](../../website/docs/events.md)`. Eine Prüfung kann dann jeden Verweis melden, dessen
Ziel-Repository geklont ist, dessen Pfad aber fehlt.
