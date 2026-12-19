+++
id = "SEC-4"
revision = 1
title = "Material aus Live-Systemen"
short = "Material aus Live-Systemen oder von Kunden liegt außerhalb des Repos in `{{private_dir}}`."
+++

## Rule

Bewahre Exporte, Dumps, Logs, Screenshots und Dokumente aus Live-Systemen oder von Kunden außerhalb
des Repos auf, in `{{private_dir}}`, relativ zum Repo; `<repo>` steht für seinen Namen. Kopiere
oder verlinke sie nicht ins Repo; ein ignorierter Ordner darin reicht nicht.

## Why

Dateien im Arbeitsverzeichnis landen versehentlich in Commits, Archiven und im Kontext von Agents.
Ein fester Ort neben dem Repo hält sie griffbereit, ohne dieses Risiko.

## Example

Um einen Fehler nachzustellen, kommt ein Support-Export in einen Ordner `support` in
`{{private_dir}}`; der Test, der daraus entsteht, nutzt stattdessen ein kleines, erfundenes
Beispiel.
