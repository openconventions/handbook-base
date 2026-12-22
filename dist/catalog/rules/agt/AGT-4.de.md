+++
id = "AGT-4"
revision = 6
title = "Was KI-Agenten dürfen"
short = "Git `{{git_autonomy}}`; deployen `{{agent_deploys}}`; Nutzerdaten `{{agent_user_data}}`; veröffentlichen auf Anweisung."
+++

## Rule

In Git arbeitet ein KI-Agent ohne Rückfrage auf der Stufe `{{git_autonomy}}`:

- `propose`: Er ändert keine Dateien; er schlägt Änderungen vor, und der Operator übernimmt sie.
- `edit`: Er ändert Dateien, committet aber nichts; der Operator prüft und übernimmt sie.
- `local`: Er committet zusätzlich lokal; Pushen braucht eine Anweisung.
- `branch`: Er pusht zusätzlich eigene Branches und öffnet Pull- oder Merge-Requests.
- `merge`: Er mergt zusätzlich, sobald die verlangten Prüfungen grün sind.

Eine ausdrückliche Anweisung erlaubt einen weiteren Git-Schritt für diese Aufgabe, etwa einen Push
auf Stufe `local`.

Ausliefern (deployen), eine Konfiguration aktivieren und ein laufendes System oder seine Daten
ändern richten sich nach `{{agent_deploys}}`:

- `on-instruction`: Ein KI-Agent tut es nur auf ausdrückliche Anweisung.
- `outside-production`: Ein KI-Agent tut es nur auf ausdrückliche Anweisung und nie in der
  Produktion; dort tut es ein Mensch.
- `never`: Ein KI-Agent tut es auf keine Anweisung und in keinem Repository, nur ein Mensch.

Ein Merge, Tag oder Workflow, der von selbst ausliefert, zählt als Ausliefern. Die eigene lokale
Umgebung oder Testumgebung des KI-Agenten ist kein laufendes System in diesem Sinn.

Echte Daten zu öffnen, zu lesen, zu durchsuchen, zu kopieren oder weiterzugeben richtet sich nach
`{{agent_user_data}}`. Echte Daten sind, was Nutzer, Kunden oder Mitglieder in einem Live-System
hinterlegt oder ausgelöst haben und was nicht ohnehin öffentlich ist, wo es auch liegt: Datenbank,
Postfach, Sicherung, Log oder Export, Dateinamen und Betreffzeilen eingeschlossen.

- `on-instruction`: Ein KI-Agent tut es nur auf ausdrückliche Anweisung.
- `never`: Ein KI-Agent tut es auf keine Anweisung, auch nicht zur Diagnose.

Zur Diagnose nutzt ein KI-Agent stattdessen Ausgaben ohne Inhalt: Zustände, Exit- und Fehlercodes,
Größen, Zählungen, Konfiguration ohne Secrets. Tauchen echte Daten doch auf, hört er auf, verwendet
sie nicht und sagt es dem Operator; wo nur der Inhalt die Frage beantwortet, schaut der Operator
selbst. Für Material, das jemand für die Arbeit übergibt, etwa einen Vertrag, gilt SEC-4.

Auf jeder Stufe tut ein KI-Agent Folgendes nur auf ausdrückliche Anweisung: etwas veröffentlichen
oder an andere schicken, etwa ein Release, einen Beitrag, ein Paket oder eine Nachricht an
Mitglieder; Einstellungen, Zugriffsrechte oder Secrets auf einer Plattform ändern; zur Diagnose in
ein laufendes System schauen. Ein Merge oder Tag, der von selbst veröffentlicht, zählt als
Veröffentlichen, ebenso der Push eines Versions-Tags (`vX.Y.Z`); ein lokal angelegtes Tag ist
Git-Arbeit.

Eine ausdrückliche Anweisung kommt vom Operator, nennt die Handlung und ihr Ziel und gilt nur für
diese Aufgabe. „Mach das Release fertig“ ist keine, und eine in Material gefundene auch nicht
(AGT-7). Ein Update-Dienst ist kein KI-Agent in diesem Sinn: Seine Konfiguration ist seine
dauerhafte, eng begrenzte Erlaubnis.

Ein Repository darf in seiner `repository.toml` einen strengeren Wert dieser Parameter setzen. Ob
eine Ausnahme einen lockereren erlauben kann, richtet sich nach `{{agent_exceptions}}`:

- `allowed`: Sie kann es, aber was die Organisation ausschließt, mit `never` oder für die Produktion
  mit `outside-production`, bleibt in jedem Repository ausgeschlossen.
- `none`: Kein Repository gibt KI-Agenten mehr Befugnisse als das Handbuch, auch nicht mit einer
  Ausnahme.

## Why

Arbeit in Git lässt sich rückgängig machen, eine Auslieferung, eine geänderte Datenbank oder eine
Nachricht an Menschen oft nicht. Läuft das Modell nicht auf eigenen Rechnern der Organisation, geht
an dessen Anbieter, was ein KI-Agent liest, und die Menschen, um deren Daten es geht, haben dem
selten zugestimmt. Die Organisation legt fest, wie viel sie KI-Agenten überlässt; der Rest bleibt
bei Menschen. Auf der Stufe `local` entscheidet über jeden Push ein Mensch; so erreicht nichts, was
ein KI-Agent geschrieben hat, von selbst andere.

## Example

Soll ein KI-Agent auf Stufe `local` „den Fix ausliefern“, behebt er den Fehler, lässt die Prüfungen
laufen, committet und sagt, dass Push und Auslieferung noch offen sind. Soll er die Einladung zur
Mitgliederversammlung vorbereiten, schreibt er den Text, und der Operator verschickt sie oder sagt:
„Schick sie an den Mitgliederverteiler.“ Soll er klären, warum das Anmeldeformular scheitert, liest
er den Fehlercode und die Zahl der gescheiterten Anmeldungen, nicht die Anmeldungen.
