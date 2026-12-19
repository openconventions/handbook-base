+++
id = "DEP-1"
revision = 1
title = "Automatische Updates von Abhängigkeiten"
short = "Abhängigkeiten sind festgelegt und werden von einem automatischen Update-Dienst aktuell gehalten."
+++

## Rule

Lege Abhängigkeiten über Lockfiles oder exakte Versionen fest und lass einen automatischen Dienst
Updates als Pull- oder Merge-Requests vorschlagen, mindestens für Sicherheitskorrekturen. Updates
durchlaufen dieselben Checks und Reviews wie jede andere Änderung.

## Why

Kleine, regelmäßige Updates lassen sich leichter prüfen als seltene, große Sprünge, und
Sicherheitskorrekturen kommen an, ohne dass jemand danach Ausschau halten muss.

## Example

Ein Update-Dienst, in der Referenz-Einrichtung etwa Renovate oder Dependabot, bündelt kleinere
Updates einmal pro Woche und öffnet Sicherheitsupdates sofort.
