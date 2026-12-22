+++
id = "AGT-4"
revision = 3
title = "Was KI-Agenten dürfen"
short = "Git-Befugnis `{{git_autonomy}}`; Ausliefern, Live-Systeme und Veröffentlichen nur auf ausdrückliche Anweisung."
+++

## Rule

In Git arbeitet ein KI-Agent ohne Rückfrage auf der Stufe `{{git_autonomy}}`:

- `propose`: Er ändert keine Dateien; er schlägt Änderungen vor, etwa als Diff, und der Operator
  übernimmt sie.
- `edit`: Er ändert Dateien im Arbeitsverzeichnis, committet aber nichts; der Operator prüft die
  Änderungen und übernimmt sie.
- `local`: Er committet zusätzlich lokal; Pushen braucht eine Anweisung.
- `branch`: Er pusht zusätzlich eigene Branches und öffnet Pull- oder Merge-Requests.
- `merge`: Er mergt zusätzlich, sobald die verlangten Prüfungen grün sind.

Die Stufe sagt, was ein KI-Agent ohne Rückfrage tut. Die ausdrückliche Anweisung des Operators für
eine Aufgabe erlaubt einen weiteren Git-Schritt für diese Aufgabe, etwa einen Commit auf Stufe
`edit` oder einen Push auf Stufe `local`. Ein Repository darf in seiner `repository.toml` eine
strengere Stufe setzen, eine lockerere nur mit einer Ausnahme. Ein Update-Dienst ist kein KI-Agent
in diesem Sinn: Seine Konfiguration ist seine dauerhafte, eng begrenzte Erlaubnis.

Auf jeder Stufe liefert ein KI-Agent nur auf ausdrückliche Anweisung des Operators für diese
Aufgabe aus (Deployment), ändert Live-Systeme oder liest ihre Daten. Ein Merge oder Tag, der von
selbst ausliefert, zählt als Auslieferung; auf Stufe `merge` braucht ein solcher Merge also
ebenfalls diese Anweisung. Etwas veröffentlichen oder an andere Menschen senden, etwa Releases,
Beiträge, Rundbriefe oder Nachrichten an Mitglieder oder Kunden, darf ein KI-Agent nur auf
ausdrückliche Anweisung des Operators.

Einen Git-Tag im lokalen Repository anzulegen ist Git-Arbeit. Ein Versions-Tag (`vX.Y.Z`) markiert
ein Release; ihn zu pushen ist also Veröffentlichen und braucht auf jeder Stufe die ausdrückliche
Anweisung des Operators, auch wenn sein Release von selbst niemanden erreicht, etwa ein privates
Image, das noch niemand ausrollt, ebenso der Push jedes anderen Tags, der von selbst etwas
veröffentlicht oder ausliefert.

## Why

Arbeit in Git lässt sich rückgängig machen; eine Auslieferung, eine Änderung in einem Live-System
oder eine Nachricht an Menschen oft nicht. Die Organisation legt fest, wie viel Git-Arbeit sie
KI-Agenten überlässt; der Rest bleibt bei Menschen.

## Example

Soll ein KI-Agent auf Stufe `local` „den Fix ausliefern“, behebt er den Fehler, lässt die Prüfungen
laufen, committet und sagt, dass Push und Auslieferung noch offen sind; das Auslieferungsskript
startet er nicht von sich aus. Soll er die Einladung zur Mitgliederversammlung vorbereiten, schreibt
er den Text und die Liste der Empfänger, und der Operator verschickt sie oder weist ihn an, sie zu
verschicken.
