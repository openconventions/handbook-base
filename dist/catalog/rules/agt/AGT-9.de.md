+++
id = "AGT-9"
revision = 1
title = "Eine Korrektur wird zur Prüfung"
short = "Eine Korrektur endet möglichst in einer Prüfung oder sichereren Schnittstelle; Text nur, wo es Urteil braucht."
+++

## Rule

Korrigiert der Operator einen KI-Agenten, ende die Korrektur möglichst in einer Prüfung, die den
Fehler maschinell findet, etwa eine Lint-Regel, ein Typ oder ein Test, oder in einer Schnittstelle,
die ihn unmöglich macht. Schreib nur dort Text in die `AGENTS.md`, nach `.agents/` oder in einen
Skill, wo es Urteil braucht, und dann kurz. Die Übergabe (AGT-6) nennt die neue Prüfung.

Bevor eine einzelne Korrektur zur allgemeinen Regel wird, prüf ihren Zusammenhang: Gilt sie nur für
diesen Fall, diese Datei oder diese Phase? Frag im Zweifel den Operator, statt zu verallgemeinern.

## Why

Eine Regel in Prosa hält nur, solange sie jemand liest; eine Prüfung hält bei jedem Lauf, und eine
Schnittstelle, die den Fehler nicht zulässt, braucht keine von beiden. KI-Agenten nehmen eine
einzelne Korrektur zudem gern als dauerhaftes Gesetz und biegen danach alles darauf zurecht.

## Example

Ein KI-Agent schreibt eine Uhrzeit ohne Zeitzone in den Ablaufplan. Statt „immer mit Zeitzone“ in
der `AGENTS.md` bekommt der Ablaufplan einen Typ, der nur Zeitpunkte mit Zone annimmt, und einen
Test für den Wechsel auf die Sommerzeit. Die Übergabe nennt beide.
