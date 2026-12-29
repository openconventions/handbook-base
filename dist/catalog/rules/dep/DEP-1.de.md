+++
id = "DEP-1"
revision = 3
title = "Automatische Updates von Abhängigkeiten"
short = "Ein automatischer Dienst schlägt Updates für alles Gepinnte vor; die Sicherheitswarnungen der Plattform bleiben an."
+++

## Rule

Lass einen automatischen Dienst Updates als Pull- oder Merge-Requests vorschlagen, für alles, was
gepinnt ist (CODE-2): Pakete und Lockfiles, aber auch CI-Actions, Container-Images und vendorte
Releases. Er schlägt mindestens Sicherheitskorrekturen vor. Lass außerdem die Sicherheitswarnungen
der Plattform für Abhängigkeiten eingeschaltet.

Updates durchlaufen dieselben Prüfungen wie jede andere Änderung. In einem öffentlichen Repository
übernimmt der Dienst nichts aus privaten Repositorys in seine Pull-Requests, etwa deren
Release-Notes.

## Why

Kleine, regelmäßige Updates lassen sich leichter prüfen als seltene, große Sprünge, und die meisten
Sicherheitskorrekturen kommen an, ohne dass jemand danach Ausschau halten muss; die übrigen nennt
DEP-2. Ein Pin, den der Dienst nicht sieht, etwa eine Action in einem Workflow, veraltet unbemerkt.

## Example

Der Dienst bündelt Minor-Updates einmal pro Woche und öffnet Sicherheitsupdates sofort. Er erneuert
auch die Versionen der CI-Actions und die Image-Tags im `Dockerfile`, nach denen sonst niemand sähe.
