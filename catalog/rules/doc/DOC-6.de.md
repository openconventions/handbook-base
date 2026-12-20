+++
id = "DOC-6"
revision = 1
title = "Das README sagt was, warum und wie man anfängt"
short = "Das README sagt, was das Repository ist und warum, zeigt den Einstieg und verlinkt die Dokumentation."
+++

## Rule

Beginn das README damit, was das Repository ist und warum es es gibt, zeig den Einstieg mit den
wichtigsten Befehlen oder Schritten und verlinke die übrige Dokumentation. Sobald es einen Ordner
`docs/` gibt, ist `docs/README.md` seine Übersicht und beginnt mit einer Tabelle wie „Ich will …“
oder „Was liegt wo“.

Dieser Aufbau hat sich bewährt; er ist ein Leitfaden, keine Schablone, und Text, Ton und weitere
Abschnitte dürfen zum Repository passen:

| Teil | Inhalt |
| --- | --- |
| Kopf | Der Titel, ein Satz, was das Repository ist, ein bis zwei zum Warum; optional eine Zeile mit den wichtigsten Eckdaten |
| Einstieg | Die drei, vier wichtigsten Befehle oder Schritte |
| Inhalt | Was das Repository enthält oder betreibt, als Tabelle oder kurze Liste, die jeden Teil verlinkt |
| Dokumentation | Ein Link auf `docs/README.md` und die wichtigsten Seiten |
| Aufbau | Ein Baum der Ordner mit je einer Zeile |
| Grundregeln | Höchstens fünf Punkte; der letzte schickt KI-Agenten zur `AGENTS.md` |

Teile ohne Inhalt entfallen; ein kleines Repository kommt mit Kopf, Einstieg und Dokumentation aus.

## Why

Das README ist die erste Seite, die Menschen und KI-Agenten öffnen. Steht dort, was das Repository
ist und wie man loslegt, braucht niemand zu fragen, und die Übersicht in `docs/` führt von dort
weiter.

## Example

Das README des Repositorys `website` des Vereins sagt in einem Satz, dass es die öffentliche
Website des Vereins enthält, zeigt, wie man eine Seite in der Vorschau ansieht und eine Änderung
veröffentlicht, und verlinkt auf `docs/README.md`, deren Tabelle mit „Ich will einen Termin
eintragen“ beginnt.
