+++
id = "DOC-7"
revision = 2
title = "Entscheidungen werden festgehalten"
short = "Schwer umkehrbare Entscheidungen haben einen maßgeblichen Eintrag, standardmäßig je eine Datei in `{{decisions_dir}}`."
+++

## Rule

Halte Entscheidungen fest, die sich nur teuer umkehren lassen oder nach denen andere fragen werden,
etwa zu Aufbau, Werkzeugen, Datenformaten, Lizenzen, Beiträgen oder den Regeln der Mitgliedschaft:
Kontext, betrachtete Optionen, Entscheidung und Folgen. Standardmäßig schreibst du eine Datei je
Entscheidung in `{{decisions_dir}}`; [MADR](https://adr.github.io/madr/) ist dafür ein gutes
Format.

Entscheidungen dürfen stattdessen an anderen Orten stehen, etwa in einem Issue-Tracker, im
Protokoll einer Sitzung oder in einer Spezifikation, solange jede Entscheidung genau einen
maßgeblichen Ort hat und das README oder die `AGENTS.md` sagt, wo die Entscheidungen stehen. Eine
Entscheidung aus einer Sitzung verlinkt auf deren Protokoll (siehe GOV-1). Ändert oder ersetzt
eine spätere Entscheidung eine frühere, halte sie als neuen Eintrag fest und markiere den alten als
abgelöst, mit einem Verweis auf den neuen, statt ihn zu löschen oder umzuschreiben.

## Why

Die Gründe hinter einer Entscheidung gehen zuerst verloren. Ohne sie wiederholt man alte
Diskussionen oder macht Entscheidungen rückgängig, deren Gründe noch gelten. Ein sichtbarer
Verweis vom alten Eintrag zeigt sofort, ob eine Entscheidung noch gilt.

## Example

Die Entscheidungsnotiz `0003-store-sessions-in-the-database.md` in `{{decisions_dir}}` nennt die
verglichenen Optionen, die gewählte und was sie kostet. Der Verein hält seine Entscheidungen
stattdessen im Protokoll der Mitgliederversammlung fest, und sein README sagt das. Erhöht die
Mitgliederversammlung 2027 den Jahresbeitrag, bekommt der Beschluss von 2024, der ihn festgelegt
hat, den Vermerk „abgelöst“ mit einem Link auf das neue Protokoll.
