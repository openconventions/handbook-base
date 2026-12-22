+++
id = "CODE-9"
revision = 2
title = "Eine erklärte Umgebung für die Werkzeuge"
short = "Die Werkzeuge eines Repositorys kommen aus einer erklärten, festgelegten Umgebung für lokale Arbeit und CI."
+++

## Rule

Erkläre jedes Werkzeug, das ein Befehl des Repositorys aufruft, etwa Laufzeitumgebungen, Compiler,
Linter und Skript-Interpreter, in einer Umgebung, die zum Repository gehört und über ihr Lockfile
festgelegt ist (CODE-2). Nenne in der Umgebung selbst die Plattformen, auf denen sie läuft, und
prüfe genau diese. Außer dieser Umgebung und dem, was sie zum Start braucht, wird nichts auf dem
Rechner erwartet, und lokale Arbeit und CI betreten dieselbe Umgebung.

Container bleiben für Dienste und für die Images, die ausgeliefert werden, und ein Image-Build nennt
seine Zielplattform. Skripte laufen in der Umgebung oder laden ihre festgelegten Werkzeuge selbst.
Zeilenenden sind LF, und zwei Dateinamen unterscheiden sich nie nur in Groß- und Kleinschreibung.

## Why

Ein Werkzeug, das nur global installiert ist, läuft auf einem Rechner und fehlt auf dem nächsten,
oft dem eines KI-Agenten oder der CI. Ein Image, das auf einem ARM-Rechner ohne genannte Plattform
gebaut wird, startet auf einem x86-Server nicht. Zeilenenden, die zwischen Systemen wechseln,
brechen Skripte und Diffs, und Namen, die sich nur in der Schreibung unterscheiden, kollidieren
unter macOS und Windows.

## Example

Das Repository beschreibt seine Umgebung in einem Dev Container oder in der Datei eines
Versionsmanagers mit committetem Lockfile. Wer es klont, betritt die Umgebung und ruft das Prüftor
auf; die CI macht dasselbe.
