+++
id = "GIT-2"
revision = 2
title = "Der Hauptbranch bleibt grün; Branches leben kurz"
short = "Der Hauptbranch ist immer grün; gearbeitet wird auf kurzlebigen Branches, standardmäßig `<type>/<short-name>`."
+++

## Rule

Halte den Hauptbranch grün: Jeder Stand darauf besteht die Prüfungen des Repositorys. Arbeite auf
kurzlebigen Branches und führe sie bald zurück (GIT-3). Ein guter Standard für ihre Namen ist
`<type>/<short-name>`, mit den Typen aus GIT-1; Branches des Update-Dienstes behalten die Namen, die
er ihnen gibt.

Kleinigkeiten wie ein Tippfehler dürfen direkt auf den Hauptbranch, wenn die Prüfungen grün sind
und das Repository es nicht verbietet. Ein Repository darf strenger sein und Commits direkt auf
dem Hauptbranch ablehnen; eines, das Live-Systeme steuert, etwa eine Host-Konfiguration, führt
jede Änderung über einen Branch und das Review, das ihr Risiko verlangt (WORK-3).

## Why

Kurze Branches heißen kleine Merges und wenig Konflikte, gerade wenn Menschen und KI-Agenten
parallel arbeiten. Für einen Tippfehler einen Branch und einen Pull-Request zu verlangen, wäre
Zeremonie.

## Example

`feat/event-groups` und `docs/handbook` werden innerhalb weniger Tage gemergt;
`renovate/vitest-3.x` gehört dem Update-Dienst. In `infra` lehnen ein Hook `pre-commit` und der
Branch-Schutz der Plattform Commits direkt auf `main` ab.
