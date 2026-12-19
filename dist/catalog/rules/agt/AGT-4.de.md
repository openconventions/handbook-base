+++
id = "AGT-4"
revision = 1
title = "Was Agents dürfen"
short = "Git-Befugnis `{{git_autonomy}}`; Deployments, Produktion und Veröffentlichungen nur auf Auftrag des Operators."
+++

## Rule

In Git arbeitet ein Agent ohne Rückfrage auf der Stufe `{{git_autonomy}}`:

- `propose`: Er schlägt Änderungen vor; der Operator übernimmt sie.
- `local`: Er ändert Dateien und committet lokal; Pushen braucht einen Auftrag.
- `branch`: Er pusht zusätzlich eigene Branches und öffnet Pull- oder Merge-Requests.
- `merge`: Er merged zusätzlich, sobald die verlangten Checks grün sind.

Auf jeder Stufe deployt ein Agent, ändert Produktivsysteme oder liest Produktivdaten nur auf
ausdrücklichen Auftrag des Operators für diese Aufgabe. Ein Merge oder Tag, der von selbst
deployt, zählt als Deployment; auf Stufe `merge` braucht ein solcher Merge also ebenfalls diesen
Auftrag. Etwas für Nutzer veröffentlichen, etwa Releases, Nachrichten oder Beiträge, darf ein
Agent nur auf ausdrücklichen Auftrag des Operators.

## Why

Arbeit in Git lässt sich rückgängig machen; ein Deployment, eine Änderung in Produktion oder eine
Nachricht an Nutzer oft nicht. Die Organisation legt fest, wie viel Git-Arbeit sie Agents
überlässt; der Rest bleibt bei Menschen.

## Example

Soll ein Agent auf Stufe `local` „den Fix ausliefern“, behebt er den Fehler, lässt die Checks
laufen, committet und fragt vor dem Push. Das Deploy-Skript startet er nur, wenn der Operator das
Deployment verlangt.
