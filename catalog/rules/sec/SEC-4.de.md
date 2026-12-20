+++
id = "SEC-4"
revision = 1
title = "Material aus Live-Systemen und über Menschen"
short = "Material aus Live-Systemen, von Kunden oder Mitgliedern liegt außerhalb des Repositorys in `{{private_dir}}`."
+++

## Rule

Bewahre Exporte, Datenbankabzüge, Logs, Bildschirmfotos und Dokumente aus Live-Systemen oder über
echte Menschen, etwa Kunden oder Mitglieder, außerhalb des Repositorys auf, in `{{private_dir}}`,
relativ zum Repository; `<repo>` steht für seinen Namen. Kopiere oder verlinke sie nicht ins
Repository; ein ignorierter Ordner darin reicht nicht.

## Why

Dateien im Arbeitsverzeichnis landen versehentlich in Commits, Archiven und im Kontext von
KI-Agenten. Ein fester Ort neben dem Repository hält sie griffbereit, ohne dieses Risiko.

## Example

Um einen Fehler nachzustellen, kommt ein Support-Export in einen Ordner `support` in
`{{private_dir}}`; der Test, der daraus entsteht, nutzt stattdessen ein kleines, erfundenes
Beispiel. Der Kontoauszug des Kassenwarts für den Jahresabschluss kommt ebenfalls nach
`{{private_dir}}`, und das Repository enthält nur die Vorlage des Berichts.
