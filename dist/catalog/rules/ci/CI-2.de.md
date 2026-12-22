+++
id = "CI-2"
revision = 1
title = "Workflows sind sparsam und haben nur nötige Rechte"
short = "CI-Jobs haben Zeitlimits und Leserechte; Actions sind auf Commits gepinnt, Zugangsdaten bleiben nicht liegen."
+++

## Rule

Bau jeden CI-Workflow so, dass

- jeder Job ein Zeitlimit hat und ein neuerer Lauf für denselben Branch oder dasselbe Tag einen
  älteren abbricht, außer bei einem Release, das immer zu Ende läuft;
- er seine Werkzeuge aus derselben festgelegten Umgebung holt wie ein lokaler Lauf (CODE-9) und eine
  Matrix nur mit Grund hat;
- sein Token standardmäßig nur lesen darf; Schreibrechte bekommen nur Jobs, die nur für
  Versions-Tags laufen, oder Deployment-Jobs des Hauptbranches in einer geschützten Umgebung;
- jede fremde Action und jeder wiederverwendete Workflow auf den vollen Commit-Hash gepinnt ist, mit
  der Version als Kommentar;
- ein Checkout keine Zugangsdaten behält und ein späterer Schritt, der Zugriff auf das Repository
  braucht, das Token nur für diesen Schritt bekommt.

## Why

Ein hängender oder doppelter Lauf verbrennt Minuten, die dann für Releases fehlen. Zu weite Rechte
machen aus einer kompromittierten Abhängigkeit oder Action einen Schreibzugriff auf das Repository;
das Tag einer Action lässt sich verschieben, ihr Commit-Hash nicht. Zugangsdaten, die in einem
Checkout liegen bleiben, kann jeder spätere Schritt lesen.

## Example

Die Prüfung eines Pull-Requests darf das Repository lesen und sonst nichts, und nach fünfzehn
Minuten wird sie abgebrochen. Schreiben darf nur der Job, der ein Release baut, und er läuft nur für
ein Versions-Tag.
