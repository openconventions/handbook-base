+++
id = "AGT-3"
revision = 1
title = "Repos folgen einem festgelegten Handbuch-Release"
short = "Ein Repo legt ein Handbuch-Release in `{{handbook_dir}}` fest und listet seine Abweichungen in der AGENTS.md."
+++

## Rule

Vendore ein Release des Handbuchs der Organisation nach `{{handbook_dir}}`, prüfe es gegen sein
Manifest und aktualisiere es wie jede andere Abhängigkeit. Verlinke oder kopiere seinen Kern für
Agents nach `.agents/handbook.md` und beginne die `AGENTS.md` mit der Anweisung, ihn zu lesen.

Liste die Abweichungen des Repos in der `AGENTS.md` unter der Überschrift „Deviations from the
handbook“ oder „Abweichungen vom Handbuch“, ein Eintrag je Regel: `- ID: Begründung`, mit einer
Begründung von mindestens einem ganzen Satz.

## Why

Ein festgelegtes Release zeigt, welchen Regeln ein Repo folgt, und lässt es bewusst aktualisieren.
Ein fester Ort für Abweichungen hält sie für Menschen, Agents und das Audit sichtbar.

## Example

```markdown
## Abweichungen vom Handbuch

- GIT-1: Die Commits kommen vom Seitengenerator, der eigene Nachrichten schreibt.
```
