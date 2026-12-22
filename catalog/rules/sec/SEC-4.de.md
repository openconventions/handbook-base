+++
id = "SEC-4"
revision = 4
title = "Material aus Live-Systemen und über Menschen"
short = "Material aus Live-Systemen, von Kunden oder Mitgliedern liegt in `{{private_dir}}`, nie in Git oder einem Build."
+++

## Rule

Bewahre Exporte, Datenbankabzüge, Logs, Bildschirmfotos und Dokumente aus Live-Systemen oder über
echte Menschen, etwa Kunden oder Mitglieder, in `{{private_dir}}` auf, relativ zum Repository; ein
`<repo>` darin steht für den Namen des Repositorys. Übernimm sie oder Namen und Zahlen daraus nie
ins Repository, auch nicht abgewandelt.

Lies sie nur, wenn die Aufgabe es braucht. Ein KI-Agent liest dort nur, was seine Aufgabe oder die
`AGENTS.md` des Repositorys ausdrücklich erlaubt; Sperren in den Einstellungen eines KI-Agenten
erfassen einen Ordner außerhalb des Repositorys meist nicht. Eine strengere Regel für KI-Agenten,
etwa AGT-4 für echte Daten von Nutzern, geht vor.

Ein Ordner außerhalb des Repositorys ist der sicherere Ort. Liegt `{{private_dir}}` darin, lass Git
diesen Ordner ignorieren und halte ihn aus Builds, Archiven und Build-Speichern heraus.

## Why

Dateien im Arbeitsverzeichnis landen versehentlich in Commits, Archiven, Build-Eingaben und im
Kontext von KI-Agenten. Außerhalb des Repositorys kann nichts davon passieren; ein Ordner darin
bleibt nur sicher, solange jeder dieser Ausschlüsse hält.

## Example

Der Kontoauszug des Kassenwarts für den Jahresabschluss kommt nach `{{private_dir}}`, und das
Repository enthält nur die Vorlage des Berichts. Ein Test, der das Problem eines Mitglieds
nachstellt, nutzt ein kleines, erfundenes Beispiel.
