+++
id = "AGT-3"
revision = 1
title = "Repositorys folgen einem festgelegten Handbuch-Release"
short = "Ein Repository legt ein Handbuch-Release in `{{handbook_dir}}` fest und listet Abweichungen in der AGENTS.md."
+++

## Rule

Vendore ein Release des Handbuchs der Organisation nach `{{handbook_dir}}`: eine committete Kopie,
gegen ihr Manifest geprüft und bewusst aktualisiert, wie CODE-8 es für geteilte Bausteine
beschreibt. Verlinke
oder kopiere ihren Kern für KI-Agenten nach `.agents/handbook.md` und beginne die `AGENTS.md` mit
der Anweisung, ihn zu lesen.

Liste die Abweichungen des Repositorys in der `AGENTS.md` unter der Überschrift „Deviations from
the handbook“ oder „Abweichungen vom Handbuch“, ein Eintrag je Regel: `- ID: Begründung`, mit
einer Begründung von mindestens einem ganzen Satz.

## Why

Ein festgelegtes Release zeigt, welchen Regeln ein Repository folgt, und lässt es bewusst
aktualisieren. Ein fester Ort für Abweichungen hält sie für Menschen, KI-Agenten und das Audit
sichtbar.

## Example

```markdown
## Abweichungen vom Handbuch

- DOC-8: Die eingescannten Protokolle behalten die Dateinamen, die der Scanner des Archivs
  vergibt, weil das Verzeichnis des Archivs auf sie verweist.
```
