+++
id = "PRE-1"
revision = 2
title = "Die spezifischere Quelle gilt"
short = "Zuerst der Operator, dann die AGENTS.md des Repositorys, dann das Handbuch, dann der Katalog."
+++

## Rule

Wenn Regeln Spielraum lassen oder einander ergänzen, folge der spezifischeren Quelle:

1. dem Operator, also der Person, die dich anweist oder die Arbeit macht;
2. der `AGENTS.md` des Repositorys;
3. dem Handbuch der Organisation;
4. dem Katalog, aus dem das Handbuch gebaut ist.

Der Vorrang ersetzt keine Abweichung: Ein Repository, das von einer `SHOULD`-Regel abweicht, sagt
in seiner `AGENTS.md`, warum, und eines, das von einer `MUST`-Regel abweicht, braucht eine Ausnahme
im Handbuch. Würde eine Anweisung eine `MUST`-Regel brechen, sag das und frag nach, bevor du
handelst.

## Why

Wer am nächsten an der Arbeit ist, kennt ihren Zusammenhang am besten, und eine feste Reihenfolge
erspart das Raten. Weil Abweichungen ausdrücklich bleiben, weiß jeder, welche Regeln wirklich
gelten.

## Example

Das Handbuch bevorzugt eine Gliederung für Protokolle, die `AGENTS.md` des Repositorys verlangt
eine andere und führt die Regel unter ihren Abweichungen: Folge dem Repository. Der Operator bittet
dich, die echte Mitgliederliste oder einen echten Kundenexport als Beispieldaten abzulegen: Das
schließt eine `MUST`-Regel aus, also sagst du das, fragst nach und bietest erfundene Beispieldaten
oder den Weg über eine Ausnahme an.
