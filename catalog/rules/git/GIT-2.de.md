+++
id = "GIT-2"
revision = 2
title = "Der Hauptbranch bleibt grün; Branches leben kurz"
short = "Der Hauptbranch ist immer grün; gearbeitet wird auf kurzlebigen Branches, standardmäßig `<type>/<short-name>`."
+++

## Rule

Halte den Hauptbranch grün: Jeder Stand darauf besteht die Prüfungen des Repositorys. Arbeite auf
kurzlebigen Branches und führe sie bald zurück (GIT-3). Ein guter Standard für ihre Namen ist
`<type>/<short-name>`, mit den Typen aus GIT-1; ein Update-Dienst benennt seine selbst.

Kleinigkeiten wie ein Tippfehler dürfen direkt auf den Hauptbranch, wenn die Prüfungen grün sind und
das Repository es nicht verbietet. Eines, das Live-Systeme steuert, führt jede Änderung über einen
Branch und eine unabhängige Prüfung (WORK-3).

## Why

Kurze Branches heißen kleine Merges und wenig Konflikte, gerade wenn Menschen und KI-Agenten
parallel arbeiten. Für einen Tippfehler einen Branch und einen Pull-Request zu verlangen, wäre
Zeremonie.

## Example

`feat/event-groups` und `docs/opening-hours` werden innerhalb weniger Tage gemergt.
