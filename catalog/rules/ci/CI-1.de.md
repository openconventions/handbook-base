+++
id = "CI-1"
revision = 3
title = "Zuerst lokal prüfen; die CI läuft nach `ci_runs = {{ci_runs}}`"
short = "Das Prüftor läuft lokal, bevor eine Arbeit als fertig gilt; die CI läuft von selbst nach `ci_runs = {{ci_runs}}`."
+++

## Rule

Das ganze Prüftor läuft lokal, bevor eine Änderung als fertig gilt; die CI ersetzt diesen Lauf
nicht.

Die CI läuft von selbst bei `{{ci_runs}}`:

- `every-change`: Sie führt das ganze Prüftor bei jedem Pull- oder Merge-Request und bei
  Versions-Tags aus.
- `releases-and-updates`: Sie führt das Prüftor bei Versions-Tags und auf den Branches des
  Update-Dienstes aus (CI-3), aber nicht bei jeder Änderung; andere volle Prüfungen laufen auf
  Knopfdruck.

In beiden Fällen baut und veröffentlicht ein Versions-Tag das Release, und ein Repository, das aus
seinem Hauptbranch ausliefert, darf seine Deploy-Jobs bei jedem Push dorthin laufen lassen. Weitere
Auslöser, etwa ein nächtlicher Zeitplan, sind die eigene Wahl des Repositorys.

## Why

Ein lokaler Lauf ist sofort da und kostet nichts. Ein Runner prüft zusätzlich einen frischen
Checkout: Bei jeder Änderung findet er, was eine lokale Einrichtung verdeckt hat; nur bei Tags und
Updates zu laufen spart dagegen CI-Minuten, wo sie ein knappes Kontingent sind, und prüft trotzdem
die Branches, an denen kein Mensch sitzt.

## Example

Ein öffentliches Repository bleibt bei `every-change`, weil seine Minuten frei sind und die
Pull-Requests von Mitwirkenden auf einer sauberen Maschine geprüft werden. Ein privates mit kleinem
Kontingent setzt `releases-and-updates`.
