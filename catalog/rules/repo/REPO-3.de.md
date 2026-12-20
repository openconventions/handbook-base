+++
id = "REPO-3"
revision = 1
title = "Öffentlich wird ein Repository nur durch Entscheidung"
short = "Öffentlich wird ein Repository nur durch eine bewusste Entscheidung; ohne sie beginnt ein neues Repository privat."
+++

## Rule

Mach ein Repository nur durch eine bewusste Entscheidung der Personen oder der Rolle öffentlich,
die die Organisation dafür nennt, und halte diese Entscheidung fest (siehe DOC-7). Ohne eine solche
Entscheidung legst du ein neues Repository privat an. Eine stehende Entscheidung zählt, etwa die
eines Open-Source-Projekts, dass seine Repositorys von Anfang an öffentlich sind; die
Voreinstellung einer Plattform zählt nicht.

Bevor ein bestehendes Repository öffentlich wird, prüf seine ganze Historie, nicht nur die heutigen
Dateien, auf Geheimnisse und Personendaten (siehe SEC-1 und SEC-2).

## Why

Ein versehentlich öffentliches Repository lässt sich nicht zurückholen: Klone, Forks, Caches und
Archive behalten, was sichtbar war. Ein privates lässt sich jederzeit öffnen.

## Example

Der Vorstand des Vereins beschließt in seiner Sitzung, das Repository `website` zu öffnen; das
Protokoll hält den Beschluss fest (GOV-1), und der Schriftführer prüft die Historie, bevor er es
umstellt. Ein Open-Source-Projekt hält einmal fest, dass alle seine Repositorys öffentlich sind,
und legt neue deshalb gleich öffentlich an.
