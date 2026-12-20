+++
id = "CODE-9"
revision = 1
title = "Eine erklärte Umgebung für die Werkzeuge"
short = "Die Werkzeuge eines Repositorys kommen aus einer erklärten, festgelegten Umgebung für lokale Arbeit und CI."
+++

## Rule

Erkläre jedes Werkzeug, das ein Befehl des Repositorys aufruft, etwa Laufzeitumgebungen, Compiler,
Linter und Skript-Interpreter, in einer Umgebung, die zum Repository gehört und über ihr Lockfile
festgelegt ist (CODE-2). Nenne in der Umgebung selbst die Plattformen, auf denen sie läuft, und
prüfe genau diese; ein Repository, das nur auf einer Plattform Sinn ergibt, etwa eine
Host-Konfiguration, nennt das als Abweichung. Außer dieser Umgebung und dem, was sie zum Start
braucht, wird nichts auf dem Rechner erwartet, und lokale Arbeit und CI betreten dieselbe Umgebung.

Container bleiben für Dienste und für die Images, die ausgeliefert werden, und ein Image-Build nennt
seine Zielplattform. Skripte laufen in der Umgebung oder laden ihre festgelegten Werkzeuge selbst.
Zeilenenden sind LF, und zwei Dateinamen unterscheiden sich nie nur in Groß- und Kleinschreibung.

## Why

Ein Ort sagt, womit ein Repository gebaut wird, und lokal, in der CI und in Produktion kommt
dasselbe heraus. Ein Werkzeug, das nur global installiert ist, läuft auf einem Rechner und fehlt auf
dem nächsten, oft dem eines KI-Agenten oder der CI. Ein Image, das auf einem ARM-Rechner ohne
genannte Plattform gebaut wird, startet auf einem x86-Server nicht. Zeilenenden, die zwischen
Systemen wechseln, brechen Skripte und Diffs, und Namen, die sich nur in der Schreibung
unterscheiden, kollidieren auf den Dateisystemen von macOS und Windows.

## Example

In der Referenzumsetzung erklärt `flake.nix` eine Nix-Dev-Shell für `x86_64-linux` und
`aarch64-darwin`, `flake.lock` ist committet, und direnv betritt die Shell über eine committete
`.envrc` mit `use flake`; die CI ruft das Prüftor über `nix develop --command` auf. Dev Containers
oder mise mit committetem Lockfile sind Alternativen. Images entstehen mit
`docker build --platform linux/amd64`, und `.gitattributes` enthält `* text=auto eol=lf`.
