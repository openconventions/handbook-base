+++
id = "DOC-5"
revision = 3
title = "Ein maßgeblicher Ort für jede Aussage, der heutige Stand"
short = "Jede Aussage hat einen maßgeblichen Ort, der den heutigen Stand beschreibt; andere Stellen verlinken dorthin."
+++

## Rule

Schreib jede Tatsache, Regel oder Entscheidung an einen Ort und verlinke von überall sonst darauf.
Wo eine Kopie unvermeidbar ist, etwa bei erzeugten Dateien oder Übersetzungen, nenne den Ort des
Originals. Widersprechen sich zwei Stellen, korrigiere die maßgebliche und ersetze die andere durch
einen Link. Eine Erklärung, eine Referenz und eine Anleitung zum selben Thema dürfen nebeneinander
stehen, solange sie dieselbe Aussage nicht zweimal treffen.

Beschreib den heutigen Stand: keine Protokoll-Absätze, kein „seit Version 2“ oder „früher“. Halte
auseinander, was der Quelltext vorsieht, was jemand an einem laufenden System beobachtet hat, mit
Datum und Quelle (WORK-2), und was erst geplant ist. Geschichte steht in Git, im Changelog, in den
Entscheidungsnotizen (siehe DOC-7) oder in einem Archiv, das nie als Regel gilt.

## Why

Kopien laufen auseinander, und dann weiß niemand mehr, welche stimmt. Wer eine Seite liest, will
wissen, wie es ist, nicht wie es wurde, und ein „seit Version 2“ stimmt nach dem nächsten Release
nur noch halb.

## Example

Die `README.md` verlinkt auf die Befehle in der `AGENTS.md`, statt sie ein zweites Mal aufzuzählen.
Die Termine der Sitzungen stehen im gemeinsamen Kalender, und der Rundbrief verlinkt darauf. Zieht
die Bootsbuchung auf ein neues Formular um, beschreibt die Seite das Formular; das alte Verfahren
bleibt in der Git-Historie.
