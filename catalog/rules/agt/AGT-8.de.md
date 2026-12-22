+++
id = "AGT-8"
revision = 1
title = "Parallele Arbeit bleibt getrennt"
short = "Parallele Aufgaben bekommen eigene Arbeitskopie, Branch, Ports und Datenbanken; fremde Arbeit stoppt niemand."
+++

## Rule

Arbeiten mehrere KI-Agenten oder Menschen gleichzeitig in einem Repository, bekommt jede Aufgabe
ihre eigene Arbeitskopie auf einem eigenen Branch und eigene Ports, Datenbanken und Container. Leg
die Kopien an feste Orte, nie in einen frei benannten Ordner: die eines KI-Agenten in einen
ignorierten Ordner, den sein Werkzeug verwaltet und aufräumt, die von Hand angelegten nach
`{{worktrees_dir}}`, relativ zum Repository, ein Ordner je Branch; ein `<repo>` darin steht für den
Namen des Repositorys. Stoppe, verwirf oder überschreib nie Dienste, Branches oder Änderungen
anderer. Lass schwere Befehle unter den Sperren oder Grenzen laufen, die das Repository dafür
dokumentiert.

## Why

Zwei Läufe auf demselben Arbeitsverzeichnis oder derselben Datenbank verfälschen sich gegenseitig,
und ein gestoppter fremder Dienst kostet jemand anderen seine Arbeit. Feste Orte verhindern, dass
eine Arbeitskopie wie ein eigenes Repository aussieht.

## Example

An `website` laufen zwei Aufgaben zugleich: das Anmeldeformular in der Kopie
`website.worktrees/sign-up` neben dem Repository, die neue Fußzeile in `website.worktrees/footer`,
jede mit eigener Vorschau auf eigenem Port.
