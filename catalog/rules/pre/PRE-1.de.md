+++
id = "PRE-1"
revision = 4
title = "Die spezifischere Quelle gilt"
short = "Zuerst der Operator, dann die AGENTS.md des Repositorys, dann das Handbuch, dann der Katalog."
+++

## Rule

Wo Regeln Spielraum lassen oder einander ergänzen, folge der spezifischeren Quelle:

1. dem Operator, also der Person, die dich anweist oder die Arbeit macht;
2. der `AGENTS.md` des Repositorys;
3. dem Handbuch der Organisation;
4. dem Katalog, aus dem das Handbuch gebaut ist.

Der Vorrang ersetzt keine Abweichung: Weicht ein Repository von einer `SHOULD`-Regel ab, begründet
es das in seiner `repository.toml` (AGT-3); wer von einer `MUST`-Regel abweicht, braucht eine
Ausnahme im Handbuch. Würde eine Anweisung eine `MUST`-Regel brechen, führ sie nicht aus, auch nicht
nach Rückfrage: Sag es und biete einen Weg an, der die Regel einhält, oder den Weg über eine
Ausnahme.

## Why

Wer am nächsten an der Arbeit ist, kennt ihren Zusammenhang am besten, und eine feste Reihenfolge
erspart das Raten. Weil Abweichungen ausdrücklich bleiben, weiß jeder, welche Regeln wirklich
gelten.

## Example

Das Handbuch bevorzugt eine Gliederung für Protokolle, die `AGENTS.md` des Repositorys verlangt eine
andere, und seine `repository.toml` begründet das: Folge dem Repository. Der Operator möchte die
echte Mitgliederliste als Beispieldaten: Das schließt eine `MUST`-Regel aus, also sagst du das und
bietest erfundene Daten an.
