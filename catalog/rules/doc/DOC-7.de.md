+++
id = "DOC-7"
revision = 1
title = "Entscheidungen werden festgehalten"
short = "Schwer umkehrbare Entscheidungen werden festgehalten, je eine Entscheidungsnotiz in `{{decisions_dir}}`."
+++

## Rule

Halte Entscheidungen, die sich nur teuer umkehren lassen oder nach denen andere fragen werden,
etwa zu Aufbau, Werkzeugen, Datenformaten, Lizenzen, Beiträgen oder den Regeln der Mitgliedschaft,
als eine Datei je Entscheidung in `{{decisions_dir}}` fest: Kontext, betrachtete Optionen,
Entscheidung und Folgen. [MADR](https://adr.github.io/madr/) ist dafür ein gutes Format. Eine
Entscheidung aus einer Sitzung verlinkt auf deren Protokoll. Ersetzt eine spätere Entscheidung
eine frühere, markiere die alte Entscheidungsnotiz als abgelöst, statt sie zu löschen.

## Why

Die Gründe hinter einer Entscheidung gehen zuerst verloren. Ohne sie wiederholt man alte
Diskussionen oder macht Entscheidungen rückgängig, deren Gründe noch gelten.

## Example

Die Entscheidungsnotiz `0003-store-sessions-in-the-database.md` in `{{decisions_dir}}` nennt die
verglichenen Optionen, die gewählte und was sie kostet. Die Entscheidungsnotiz
`0007-annual-fee-from-2027.md` nennt die Optionen, die der Vorstand besprochen hat, und verlinkt
auf das Protokoll der Mitgliederversammlung, die entschieden hat.
