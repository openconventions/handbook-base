+++
id = "SEC-4"
revision = 2
title = "Material aus Live-Systemen und über Menschen"
short = "Material aus Live-Systemen, von Kunden oder Mitgliedern liegt in `{{private_dir}}`, nie in Git oder einem Build."
+++

## Rule

Bewahre Exporte, Datenbankabzüge, Logs, Bildschirmfotos und Dokumente aus Live-Systemen oder über
echte Menschen, etwa Kunden oder Mitglieder, in `{{private_dir}}` auf, relativ zum Repository;
`<repo>` steht für seinen Namen. Lies sie nur, wenn die Aufgabe es braucht, und übernimm sie oder
Namen und Zahlen daraus nie ins Repository, auch nicht abgewandelt.

Die Vorgabe `../_private/<repo>/` liegt außerhalb des Repositorys. Zeigt `{{private_dir}}` auf
einen Ordner darin, etwa `.project-sources/`, lass Git diesen Ordner ignorieren und halte ihn aus
Builds, Archiven und Build-Speichern heraus.

## Why

Dateien im Arbeitsverzeichnis landen versehentlich in Commits, Archiven, Build-Eingaben und im
Kontext von KI-Agenten. Außerhalb des Repositorys kann nichts davon passieren, deshalb ist das die
sicherere Vorgabe; ein Ordner darin liegt näher, bleibt aber nur sicher, solange jeder dieser
Ausschlüsse hält.

## Example

Um einen Fehler nachzustellen, kommt ein Support-Export in einen Ordner `support` in
`{{private_dir}}`; der Test, der daraus entsteht, nutzt stattdessen ein kleines, erfundenes
Beispiel. Der Kontoauszug des Kassenwarts für den Jahresabschluss kommt ebenfalls nach
`{{private_dir}}`, und das Repository enthält nur die Vorlage des Berichts. In der
Referenzumsetzung lässt der Quellfilter des Flakes einen solchen Ordner im Repository aus dem
Nix-Store heraus.
