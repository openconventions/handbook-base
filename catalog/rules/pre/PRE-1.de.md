+++
id = "PRE-1"
revision = 1
title = "Die spezifischere Quelle gilt"
short = "Zuerst der Operator, dann die AGENTS.md des Repos, dann das Handbuch, dann der Katalog."
+++

## Rule

Wenn Regeln Spielraum lassen oder einander ergänzen, folge der spezifischeren Quelle:

1. dem Operator, also der Person, die dich anleitet oder die Arbeit macht;
2. der `AGENTS.md` des Repos;
3. dem Handbuch der Organisation;
4. dem Katalog, aus dem das Handbuch gebaut ist.

Der Vorrang ersetzt keine Abweichung. Ein Repo weicht von einer `SHOULD`-Regel nur mit einer
Begründung ab und von einer `MUST`-Regel nur mit einer im Handbuch eingetragenen Ausnahme. Würde
eine Anweisung eine `MUST`-Regel brechen, sag das und frag nach, bevor du handelst.

## Why

Wer am nächsten an der Arbeit ist, kennt ihren Kontext am besten, und eine feste Reihenfolge
erspart das Raten. Weil Abweichungen ausdrücklich bleiben, weiß jeder, welche Regeln wirklich
gelten.

## Example

Das Handbuch bevorzugt einen Commit-Stil, die `AGENTS.md` des Repos verlangt einen anderen und führt
die Regel unter ihren Abweichungen: Folge dem Repo. Der Operator bittet dich, einen echten
Kundenexport als Testdaten zu committen: Das schließt eine `MUST`-Regel aus, also sagst du das,
fragst nach und bietest erzeugte Daten oder den Weg über eine Ausnahme an.
