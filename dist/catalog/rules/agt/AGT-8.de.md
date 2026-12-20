+++
id = "AGT-8"
revision = 1
title = "Parallele Arbeit bleibt getrennt"
short = "Parallele Aufgaben bekommen eigene Arbeitskopie, Branch, Ports und Datenbanken; fremde Arbeit stoppt niemand."
+++

## Rule

Arbeiten mehrere KI-Agenten oder Menschen gleichzeitig in einem Repository, bekommt jede Aufgabe
ihre eigene Arbeitskopie auf einem eigenen Branch und eigene Ports, Datenbanken und Container. Leg
diese Kopien an feste Orte: die eines KI-Agenten in einen ignorierten Ordner, den sein Werkzeug
verwaltet und aufräumt, die von Hand angelegten nach `{{worktrees_dir}}`, relativ zum Repository,
ein Ordner je Branch; ein `<repo>` darin steht für den Namen des Repositorys. Leg nie eine Kopie
in einen frei benannten Ordner. Stoppe, verwirf oder überschreib nie Dienste, Branches oder
Änderungen anderer. Lass schwere Befehle unter den Sperren oder Grenzen laufen, die das Repository
dafür dokumentiert.

## Why

Zwei Läufe auf demselben Arbeitsverzeichnis oder derselben Datenbank verfälschen sich gegenseitig,
und ein gestoppter fremder Dienst kostet jemand anderen seine Arbeit. Mit getrennten Kopien und
Diensten stört sich nichts, und jeder Lauf bleibt für sich nachvollziehbar. Feste Orte verhindern,
dass eine Arbeitskopie wie ein eigenes Repository aussieht.

## Example

In der Referenzumsetzung ist jede Aufgabe ein Git-Worktree. Claude Code legt seine Worktrees in
`.claude/worktrees/` an, das in der `.gitignore` steht; ein von Hand angelegter Worktree für den
Branch `feat/sign-up` liegt in `website.worktrees/sign-up` neben dem Repository `website`, und sein
Entwicklungsserver läuft auf einem eigenen Port.
