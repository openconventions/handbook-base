+++
id = "SEC-4"
revision = 3
title = "Material aus Live-Systemen und über Menschen"
short = "Material aus Live-Systemen, von Kunden oder Mitgliedern liegt in `{{private_dir}}`, nie in Git oder einem Build."
+++

## Rule

Bewahre Exporte, Datenbankabzüge, Logs, Bildschirmfotos und Dokumente aus Live-Systemen oder über
echte Menschen, etwa Kunden oder Mitglieder, in `{{private_dir}}` auf, relativ zum Repository;
ein `<repo>` darin steht für den Namen des Repositorys. Lies sie nur, wenn die Aufgabe es braucht,
und übernimm sie oder Namen und Zahlen daraus nie ins Repository, auch nicht abgewandelt.

Wenn der Operator nichts anderes anweist, nutzt ein KI-Agent zur Diagnose eines Live-Systems
Ausgaben ohne Inhalt: Zustände, Exit- und Fehlercodes, Größen, Zählungen und Konfiguration ohne
Secrets. Tauchen doch Personendaten auf, hört er auf zu lesen, verwendet sie nicht und sagt es dem
Operator; wo nur der Inhalt die Frage beantwortet, schaut der Operator selbst.

Ein Ordner außerhalb des Repositorys ist der sicherere Ort. Liegt `{{private_dir}}` im Repository,
lass Git diesen Ordner ignorieren und halte ihn aus Builds, Archiven und Build-Speichern heraus.

## Why

Dateien im Arbeitsverzeichnis landen versehentlich in Commits, Archiven, Build-Eingaben und im
Kontext von KI-Agenten. Außerhalb des Repositorys kann nichts davon passieren, deshalb ist das die
sicherere Wahl; ein Ordner darin liegt näher, bleibt aber nur sicher, solange jeder dieser
Ausschlüsse hält.

## Example

Um einen Fehler nachzustellen, kommt ein Support-Export in einen Ordner `support` in
`{{private_dir}}`; der Test, der daraus entsteht, nutzt stattdessen ein kleines, erfundenes
Beispiel. Der Kontoauszug des Kassenwarts für den Jahresabschluss kommt ebenfalls nach
`{{private_dir}}`, und das Repository enthält nur die Vorlage des Berichts. In der
Referenzumsetzung lässt der Quellfilter des Flakes einen solchen Ordner im Repository aus dem
Nix-Store heraus.
