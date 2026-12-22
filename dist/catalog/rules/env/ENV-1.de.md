+++
id = "ENV-1"
revision = 1
title = "Stufen: lokal, Produktion und Staging nach `staging = {{staging}}`"
short = "Dienste werden lokal geprüft und laufen in Produktion; Staging nach `staging = {{staging}}`; feste Stände in Produktion."
+++

## Rule

Für Repositorys, die einen Dienst betreiben oder ausliefern:

| Stufe | Wo | Wofür |
| --- | --- | --- |
| Lokal | eigener Rechner, Tests in Containern oder virtuellen Maschinen | entwickeln und prüfen |
| Staging | ein Server wie in Produktion | ausprobieren, vorführen, abnehmen, Updates und Migrationen proben |
| Produktion | die Server | echter Betrieb |

Ein Dienst hat eine Staging-Stufe `{{staging}}`:

- `where-needed`: nur, wo er wirklich eine braucht, etwa für die Abnahme durch andere oder um
  Migrationen zu proben, und es darf sie auch nur so lange geben, wie sie gebraucht wird;
- `always`: jeder Dienst hat eine.

Hat ein Dienst Staging, kommt eine Änderung erst in Produktion, nachdem sie dort lief. In Produktion
läuft nur ein fester, benannter Stand: eine veröffentlichte Version oder, bei einem Repository, das
nur ausgeliefert wird, ein Commit seines Hauptbranches.

## Why

Eine Stufe kostet Pflege, Sicherungen und Aufmerksamkeit, und eine ohne Nutzer findet selten etwas,
das Tests und sorgfältige Updates nicht auch fänden. Wo Menschen Änderungen abnehmen oder Daten eine
Migration überstehen müssen, ist eine Probe auf Staging billiger als ein Fehler in Produktion.

## Example

Example Co setzt `staging = "always"`: Sein Staging folgt dem Hauptbranch, und in Produktion kommen
nur Versionen mit Tag. Ein Verein mit einer Website bleibt bei `where-needed` und hat kein Staging;
er prüft lokal und rollt sorgfältig aus.
