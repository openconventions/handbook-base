+++
id = "DEP-1"
revision = 3
title = "Automatische Updates von Abhängigkeiten"
short = "Ein automatischer Dienst schlägt Updates für alles Gepinnte vor; die Sicherheitswarnungen der Plattform bleiben an."
+++

## Rule

Lass einen automatischen Dienst Updates als Pull- oder Merge-Requests vorschlagen, für alles, was
gepinnt ist (siehe CODE-2): Pakete und Lockfiles, aber auch CI-Actions, Container-Images und
vendorte Releases. Er schlägt mindestens Sicherheitskorrekturen vor. Lass außerdem die
Sicherheitswarnungen der Plattform für Abhängigkeiten eingeschaltet.

Updates durchlaufen dieselben Prüfungen wie jede andere Änderung; welche davon sich selbst mergen,
sagt DEP-2. In einem öffentlichen Repository übernimmt der Dienst keine Release-Notes privater
Repositorys in seine Pull-Requests, wo sie jeder lesen könnte.

## Why

Kleine, regelmäßige Updates lassen sich leichter prüfen als seltene, große Sprünge, und
Sicherheitskorrekturen kommen an, ohne dass jemand danach Ausschau halten muss. Ein Pin, den der
Dienst nicht sieht, etwa eine Action in einem Workflow, veraltet unbemerkt.

## Example

Ein Update-Dienst, in der Referenzumsetzung etwa Renovate oder Dependabot, bündelt Minor-Updates
einmal pro Woche und öffnet Sicherheitsupdates sofort. Er erneuert auch die Versionen der Actions
in `.github/workflows/`, die Image-Tags im `Dockerfile` und den Release-Tag in `vendir.yml`, und
die Sicherheitswarnungen der Plattform bleiben daneben eingeschaltet.
