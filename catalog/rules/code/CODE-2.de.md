+++
id = "CODE-2"
revision = 1
title = "Werkzeuge und Abhängigkeiten sind festgelegt"
short = "Werkzeuge und Abhängigkeiten sind exakt festgelegt und committet; jedes Update ist eine eigene Änderung."
+++

## Rule

Lege Toolchain und Abhängigkeiten exakt fest und committe die Festlegung: die Lockfiles der
Paketmanager und der Werkzeugumgebung (CODE-9) und die Version des Paketmanagers selbst.
Versionsbereiche in einem Manifest sind in Ordnung, wo ein committetes Lockfile die genaue Version
festlegt. Nenne jede Version an einem Ort; eine zweite Angabe daneben, etwa eine Versionsdatei für
eine Sprache neben dem Lockfile der Umgebung, stimmt bald nicht mehr.

Füge Abhängigkeiten, Werkzeug-Inputs und Images bewusst hinzu oder aktualisiere sie bewusst, als
eigene Änderung, nie als Beifang einer anderen.

## Why

Derselbe Commit baut heute, morgen und auf jedem Rechner gleich. Ein Update, das allein kommt,
lässt sich allein prüfen, eingrenzen und zurücknehmen.

## Example

Das Repository committet `flake.lock`, `pnpm-lock.yaml` und `Cargo.lock`, und `package.json` nennt
den Paketmanager im Feld `packageManager`. Node.js kommt aus dem Lockfile der Umgebung, also gibt
es keine `.nvmrc`. Ein Fix, der eine neuere Bibliothek braucht, kommt in zwei Commits: erst das
Update, dann der Fix.
