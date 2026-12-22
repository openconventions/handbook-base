+++
id = "CODE-8"
revision = 3
title = "Geteilte Bausteine kommen als vendorte Releases"
short = "Geteilte Bausteine kommen als versionierte Releases, committet, gegen ihr Manifest geprüft, nie vor Ort bearbeitet."
+++

## Rule

Übernimm, was mehrere Repositorys teilen, etwa das Handbuch, die Marke oder eine gemeinsame
Konfiguration, als versioniertes Release des Repositorys, das es herstellt. Kopiere das Release ins
Repository (Vendoring) und committe es zusammen mit der Angabe seiner Version und Herkunft. Lass die
Prüfungen die Kopie gegen das Manifest des Releases prüfen, und aktualisiere sie bewusst, wie jede
andere Abhängigkeit (DEP-1). Ein Repository, das nur einige Dateien eines Releases braucht, darf
diese mit dem Manifest vendoren, wenn die Angabe seiner Herkunft die Auswahl nennt.

Bearbeite die Kopie nie von Hand; eine Änderung gehört ins Quell-Repository und kommt mit dessen
nächstem Release. Code, Builds und Auslieferungen lesen die geteilten Dateien aus dem Repository
selbst, nie beim Build aus einem Nachbarordner, einer privaten Quelle oder dem Netz. Was unter einer
festen Adresse liegen muss, etwa ein Icon, das eine Seite ausliefert, kopiert der Build in seine
Ausgabe; eine aus einem Release abgeleitete Datei darf committet sein, wenn die Prüfungen belegen,
dass sie dazu passt (CODE-6). Ein öffentliches Repository vendort nur, was öffentlich sein darf,
also nie ein privates Handbuch.

## Why

Container, CI und Auslieferung brauchen keinen Zugang zu einem anderen, womöglich privaten
Repository. Version, Lock und Manifest machen jeden Stand nachvollziehbar, und eine Prüfung, die
ohne Netz und Zugangsdaten arbeitet, schlägt bei Handänderungen oder fremden Dateien fehl.

## Example

`website` und `app` einer Schule nutzen deren Marke. Beide enthalten ihr Release `v3.0.0` in
`external/brand/`, mit dem Manifest und einer Zeile, die die Quelle nennt. Bekommt die Marke eine
neue Farbe, übernehmen beide `v3.1.0`, jedes, wenn es passt.
