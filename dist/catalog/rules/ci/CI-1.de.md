+++
id = "CI-1"
revision = 3
title = "Zuerst lokal prüfen; die CI läuft nach `ci_runs = {{ci_runs}}`"
short = "Das Prüftor läuft lokal, bevor eine Arbeit als fertig gilt; die CI läuft von selbst nach `ci_runs = {{ci_runs}}`."
+++

## Rule

Die CI ersetzt nicht den lokalen Lauf des ganzen Prüftors, den CODE-1 verlangt, bevor eine
Änderung als fertig gilt.

Die CI läuft von selbst bei `{{ci_runs}}`:

- `every-change`: Die CI führt das ganze Prüftor bei jedem Pull- oder Merge-Request und bei
  Versions-Tags aus.
- `releases-and-updates`: Die CI führt das Prüftor von selbst bei Versions-Tags und auf den
  Branches des Update-Dienstes aus (siehe CI-3), damit der Dienst Routine-Updates selbst mergen kann
  (siehe DEP-2), aber nicht bei jeder Änderung; die volle Prüfung anderer Branches, lange
  End-to-End-Tests oder Builds laufen per Knopfdruck.

In beiden Fällen baut und veröffentlicht ein Versions-Tag das Release (siehe REL-3), und ein
Repository, das aus seinem Hauptbranch ausliefert, darf seine Deploy-Jobs bei jedem Push dorthin
laufen lassen (siehe CI-2). Weitere Auslöser, die ein Repository darüber hinaus braucht, etwa
ein nächtlicher Zeitplan, sind bei beiden Werten seine eigene Wahl.

## Why

Ein lokaler Lauf ist sofort da und kostet nichts, und mit denselben gepinnten Werkzeugen (siehe
CODE-2) prüft der eigene Rechner dasselbe wie ein Runner. Ein Runner prüft zusätzlich einen
frischen Checkout: Bei jeder Änderung findet er, was eine lokale Einrichtung verdeckt hat; nur bei
Tags und Updates zu laufen spart dagegen CI-Minuten, wo sie ein knappes Kontingent sind, und prüft
trotzdem die Branches, an denen kein Mensch sitzt.

## Example

Ein öffentliches Repository bleibt bei `every-change`, weil seine Minuten frei sind und die
Pull-Requests von Mitwirkenden auf einer sauberen Maschine geprüft werden. Ein privates Repository
mit kleinem Kontingent setzt `ci_runs = "releases-and-updates"`; in der Referenzumsetzung startet
dort, wer einen vollen Lauf will, ihn mit `gh workflow run check.yml --ref <branch>`.
