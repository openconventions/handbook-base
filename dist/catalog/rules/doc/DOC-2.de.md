+++
id = "DOC-2"
revision = 2
title = "Seiten für Menschen haben einen Aufbau"
short = "Jede Seite für Menschen hat einen Titel, einen Satz zu ihrem Zweck und Abschnitte zweiter Ebene."
+++

## Rule

Gib jeder Seite, die für Menschen geschrieben ist, etwa einem README, einer Seite in `docs/` oder
einer Anleitung zum Mitwirken, denselben Aufbau:

- Eine Überschrift erster Ebene als Titel. Eine Unterseite darf darunter eine Navigationszeile
  haben, die zur Startseite und zur Übersicht zurückführt; das README ist die Startseite und braucht
  keine.
- Ein bis zwei Sätze, wofür die Seite da ist. Eine längere Seite darf stattdessen mit einer kurzen
  Zusammenfassung beginnen, etwa einem Zitatblock, der mit `**Kurz gesagt:**` anfängt.
- Überschriften zweiter Ebene für die Abschnitte; tiefere Ebenen nur, wo ein Abschnitt sie braucht.
- Eine Tabelle statt einer langen Liste, sobald die Einträge mehrere Eigenschaften nebeneinander
  haben.
- Hinweise als Zitatblock, der mit einer fetten Kennzeichnung beginnt, etwa `> **Tipp:** …` oder
  `> **Achtung:** …`.

Emojis auf diesen Seiten folgen DOC-3. Die Regel gilt für neue Seiten und für Seiten, die ohnehin
überarbeitet werden; niemand muss eine alte Seite nur dafür umbauen. Überschriften, die Werkzeuge
lesen, etwa die Versionsüberschriften eines Changelogs, behalten die Form, die die Werkzeuge
erwarten.

## Why

Ist jede Seite gleich aufgebaut, wissen Leser sofort, wo Zweck, Abschnitte und der Weg zurück
stehen, auf jeder Seite jedes Repositorys.

## Example

```markdown
# Bootsbuchungen

[Handbuch](../README.md) · [Übersicht](README.md)

Wie Mitglieder ein Boot buchen und was zu tun ist, wenn eines beschädigt ist.

## Ein Boot buchen

> **Achtung:** Wer allein im Einer rudern will, braucht die Freigabe des Trainers.
```
