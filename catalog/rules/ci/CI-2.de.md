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
- er seine Werkzeuge aus derselben festgelegten Umgebung holt wie ein lokaler Lauf (siehe CODE-9),
  Caches nutzt, wo sie helfen, und eine Matrix nur mit Grund hat;
- sein Token standardmäßig nur lesen darf; Schreibrechte bekommen nur Jobs, die nur für
  Versions-Tags laufen, etwa um ein Release zu bauen und zu veröffentlichen, oder
  Deployment-Jobs des Hauptbranches in einer geschützten Umgebung;
- jede fremde Action und jeder wiederverwendete Workflow auf den vollen Commit-Hash gepinnt ist,
  mit der Version als Kommentar;
- ein Checkout keine Zugangsdaten behält und ein späterer Schritt, der Zugriff auf das Repository
  braucht, das Token nur für diesen Schritt bekommt.

## Why

Ein hängender oder doppelter Lauf verbrennt Minuten, die dann für Releases fehlen. Zu weite Rechte
machen aus einer kompromittierten Abhängigkeit oder Action einen Schreibzugriff auf das Repository;
das Tag einer Action lässt sich verschieben, ihr Commit-Hash nicht. Zugangsdaten, die in einem
Checkout liegen bleiben, kann jeder spätere Schritt lesen.

## Example

In GitHub Actions, der Referenzumsetzung, setzt ein Workflow oben `permissions: contents: read`,
an jedem Job `timeout-minutes: 15` und `concurrency` mit `cancel-in-progress: true` (bei Releases
`false`), pinnt `actions/checkout@<40-stelliger SHA> # v4.2.2` und setzt am Checkout
`persist-credentials: false`. Ein Release-Schritt, der `git fetch --tags` ausführt, bekommt in
seinem eigenen `env:` `GH_TOKEN: ${{ github.token }}` und `gh` als Credential-Helper für Git.
