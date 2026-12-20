+++
id = "DATA-2"
revision = 1
title = "Rohdaten bleiben unverändert; jeder Schritt ist reproduzierbar"
short = "Rohdaten bleiben, wie sie ankamen, identifizierbare außerhalb des Repositorys; jeder Schritt danach ist ein Skript."
+++

## Rule

Bewahre Rohdaten genau so auf, wie sie angekommen sind oder aufgezeichnet wurden, schreibgeschützt
und mit einer Prüfsumme je Datei. Bearbeite sie nie; eine Korrektur ist ein Verarbeitungsschritt.

Bewahre Rohdaten, die Menschen erkennbar machen, außerhalb des Repositorys auf, in einem Speicher
mit geregeltem Zugriff, und halte die Rechtsgrundlage oder die Einwilligung fest, auf der sie
beruhen. Das Repository enthält pseudonymisierte Daten oder verweist über die Prüfsumme auf die
Rohdateien. Pseudonymisiere so früh, wie es der Zweck erlaubt.

Mach jeden Schritt von den Rohdaten bis zu den veröffentlichten Daten reproduzierbar: ein Skript
unter Versionskontrolle, ausgeführt mit gepinnten Werkzeugen und Versionen (siehe CODE-2), das aus
seinen Eingaben seine Ausgaben macht, ohne Handarbeit dazwischen. Halte fest, welches Skript in
welcher Version jede veröffentlichte Datei erzeugt hat, damit die Schritte, erneut auf die Rohdaten
angewandt, dasselbe Ergebnis liefern.

## Why

Nur unveränderte Rohdaten erlauben es, ein Ergebnis zu prüfen oder eine Auswertung mit einer
besseren Methode zu wiederholen. Eine Korrektur von Hand in einer abgeleiteten Datei geht bei der
nächsten Verarbeitung verloren, und niemand sieht, dass es sie gab. Erst eine festgehaltene Kette
von den Rohdaten bis zu jeder Abbildung macht ein Ergebnis vertrauenswürdig und wiederverwendbar.
Identifizierbare Daten in einem Repository verbreiten sich mit jedem Klon.

## Example

In der Referenzumsetzung liegen die Antworten einer Umfrage in einem Datenspeicher, den nur das
Projektteam öffnen kann, und `data/raw/SHA256SUMS` listet ihre Prüfsummen.
`scripts/pseudonymise.py` ersetzt Namen durch Codes und schreibt `data/pseudonymised/`, und
`scripts/aggregate.py` schreibt `data/published/`. Ein Befehl führt beide in der gepinnten
Umgebung aus, das Release nennt den Commit, der es erzeugt hat, und der Datenmanagementplan nennt
die Einwilligungserklärung, auf der die Antworten beruhen.
