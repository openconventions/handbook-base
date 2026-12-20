+++
id = "REL-3"
revision = 1
title = "Veröffentlichen geht ohne CI"
short = "Was veröffentlicht wird, hat einen dokumentierten lokalen Weg mit demselben Ergebnis wie die CI."
+++

## Rule

Gib allem, was du veröffentlichst, einen dokumentierten Weg, es aus einem lokalen Checkout zu bauen
und zu veröffentlichen, der dasselbe Ergebnis liefert wie die CI: dieselbe Version, dieselben
Dateien, dieselben Release-Notes. Schreib diesen Weg in die `CONTRIBUTING.md` oder das README und
halte ihn funktionsfähig, wenn sich der CI-Workflow ändert.

Ist die CI ausgefallen oder ihr Kontingent aufgebraucht, warten automatische Merges. Ein Mensch darf
ein Update dann übernehmen, nachdem er das ganze Prüftor lokal ausgeführt hat (siehe CODE-1); ein
fehlender oder roter Check ist nie ein Grund zum Mergen.

## Why

Ein Release muss auch möglich sein, wenn der CI-Dienst gestört oder sein Kontingent aufgebraucht
ist, und keine Änderung darf ungeprüft in den Hauptbranch kommen, nur weil die übliche Prüfung nicht
lief. Gepinnte Werkzeuge (siehe CODE-2) sorgen dafür, dass lokal dasselbe herauskommt wie in der CI.

## Example

In der Referenzumsetzung steht in der `CONTRIBUTING.md` als Weg zum Release: `scripts/check`
ausführen, das Tag mit `git tag -a v1.4.0` anlegen, pushen und das Release mit
`gh release create v1.4.0 --verify-tag --notes-file -` anlegen, gespeist aus dem Abschnitt der
Version im Changelog. Der Workflow für Versions-Tags führt dieselben Schritte aus.
