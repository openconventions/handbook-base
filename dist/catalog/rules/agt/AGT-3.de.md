+++
id = "AGT-3"
revision = 2
title = "Repositorys folgen einem festgelegten Handbuch-Release"
short = "Ein Repository legt ein Handbuch-Release in `{{handbook_dir}}` fest und hält Abweichungen in `repository.toml` fest."
+++

## Rule

Vendore ein Release des Handbuchs der Organisation nach `{{handbook_dir}}`: eine committete Kopie,
gegen ihr Manifest geprüft und bewusst aktualisiert, wie CODE-8 es für geteilte Bausteine
beschreibt. Verlinke
oder kopiere ihren Kern für KI-Agenten nach `.agents/handbook.md` und beginne die `AGENTS.md` mit
der Anweisung, ihn zu lesen.

Halte die dauerhaften Abweichungen des Repositorys von `SHOULD`-Regeln in seiner Deklaration
`repository.toml` fest, eine `[[explanation]]` je Regel mit ihrer ID in `rule` und einer Begründung
`reason`, und sag in der `AGENTS.md`, dass sie dort stehen. Eine Abweichung von einer `MUST`-Regel
braucht eine Ausnahme in `exceptions.toml` der Organisation, deren `scope` das Repository abdeckt;
`repository.toml` wiederholt sie nicht.

## Why

Ein festgelegtes Release zeigt, welchen Regeln ein Repository folgt, und lässt es bewusst
aktualisieren. Ein fester Ort für Abweichungen, den Werkzeuge lesen können, hält sie für
Menschen, KI-Agenten und das Audit sichtbar.

## Example

```toml
[[explanation]]
rule = "DOC-8"
reason = """Die eingescannten Protokolle behalten die Dateinamen, die der Scanner des Archivs \
vergibt, weil das Verzeichnis des Archivs auf sie verweist."""
```
