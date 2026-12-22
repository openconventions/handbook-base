+++
id = "GIT-3"
revision = 1
title = "Eine Einheit per Squash, erhaltenswerte Schritte per Merge-Commit"
short = "Eine Einheit kommt per Squash, erhaltenswerte Schritte kommen per Merge-Commit; kein Rebase-Merge."
+++

## Rule

Stell vor dem Merge eine Frage: Soll die Änderung als eine Einheit nachvollziehbar bleiben oder mit
ihren einzelnen Schritten?

| | Eine Einheit | Erhaltenswerte Schritte |
| --- | --- | --- |
| Typisch | Fix, Feature, Dokumentation, Update, Release vorbereiten | Umbau, größere Lieferung, eine Reihe von Schritten |
| Merge | Squash: ein Commit auf dem Hauptbranch | Merge-Commit (`--no-ff`): die Schritte bleiben |
| Nachricht | PR-Titel nach GIT-1; die Beschreibung sagt, warum und was folgt | ein Commit je Schritt nach GIT-1; die Merge-Nachricht fasst das Ergebnis zusammen |
| Auf dem Branch | Zwischen-, Review- und Lint-Commits sind egal | Verschieben, Umbenennen und Formatieren als eigene Commits vor dem Umbau |

Merge nicht per Rebase. Die Zahl der Commits entscheidet nichts: Ein Fix mit drei Review-Korrekturen
ist eine Einheit. Es gibt keine Pflicht, eine Arbeit auf mehrere Pull-Requests zu verteilen; dauert
sie länger als etwa eine Woche, integriere fertige Schritte früher. Pull-Requests eines
Update-Dienstes sind eine Einheit und behalten die Texte, die er schreibt.

Halte, was dauerhaft gelten muss, in Git oder in der Dokumentation fest, nie nur auf der Plattform:
PR-Seiten, Review-Kommentare und die Commits gelöschter Branches überleben einen Umzug oder ein
Aufräumen nicht verlässlich.

## Why

Der Hauptbranch soll die Geschichte in sinnvollen Einheiten erzählen, nicht in Arbeitsständen. Eine
Einheit als ein Commit lässt sich als Ganzes lesen, eingrenzen und zurücknehmen. Wo die Schritte
selbst Wert haben, zerstört ein Squash sie, und `git log --follow` und `git blame` finden die
Vorgeschichte schlechter. Ein Rebase-Merge schreibt jeden Commit neu, ohne zu zeigen, wo ein
Pull-Request anfängt und endet.

## Example

Das neue Buchungsformular mit neun Commits auf seinem Branch landet als ein Commit
`feat(booking): …`. Die Aufteilung des Kalendermoduls landet mit einem Merge-Commit: Erst ziehen die
Dateien um, dann ändert sich ihr Inhalt.
