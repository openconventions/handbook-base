+++
id = "DOC-7"
revision = 1
title = "Entscheidungen werden festgehalten"
short = "Schwer umkehrbare Entscheidungen werden festgehalten, je eine Datei in `{{decisions_dir}}`."
+++

## Rule

Halte Entscheidungen, die sich nur teuer umkehren lassen oder nach denen andere fragen werden,
etwa zu Architektur, Werkzeugen, Datenformaten oder Lizenzen, als eine Datei je Entscheidung in
`{{decisions_dir}}` fest: Kontext, betrachtete Optionen, Entscheidung und Folgen.
[MADR](https://adr.github.io/madr/) ist dafür ein gutes Format. Ersetzt eine spätere Entscheidung
eine frühere, markiere das alte Protokoll als abgelöst, statt es zu löschen.

## Why

Die Gründe hinter einer Entscheidung gehen zuerst verloren. Ohne sie wiederholt man alte
Diskussionen oder macht Entscheidungen rückgängig, deren Gründe noch gelten.

## Example

Das Protokoll `0003-store-sessions-in-the-database.md` in `{{decisions_dir}}` nennt die verglichenen
Optionen, die gewählte und was sie kostet.
