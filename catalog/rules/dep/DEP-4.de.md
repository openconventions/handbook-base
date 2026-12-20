+++
id = "DEP-4"
revision = 1
title = "Neue Abhängigkeiten sind eine bewusste Wahl"
short = "Eine neue Abhängigkeit kommt mit ihrem Zweck, dem Grund gegen Vorhandenes, ihrer Pflege und passender Lizenz."
+++

## Rule

Füge eine neue Abhängigkeit nur hinzu, wenn klar ist, wofür sie gebraucht wird, dass das
Repository oder die Plattform es nicht schon kann, dass sie gepflegt wird und dass ihre Lizenz
passt; Lizenztexte, die mit ausgeliefert werden müssen, kommen mit. Schreib das kurz in die
Commit-Nachricht oder den Pull-Request.

Ein Sicherheitsbefund in einer Abhängigkeit, der sich nicht sofort beheben lässt, wird bis zu
einem festen Datum behoben oder von der verantwortlichen Person als Risiko mit Enddatum
angenommen und festgehalten.

## Why

Jede Abhängigkeit ist Code, den niemand hier geschrieben hat, für den aber alle verantwortlich
sind: Updates, Sicherheitslücken, Lizenzpflichten. Die meisten Probleme lassen sich vorher in zwei
Minuten erkennen; später kosten sie einen Umbau. Ein angenommenes Risiko ohne Enddatum wird
vergessen.

## Example

```text
build(deps): add an iCalendar library for the calendar export

The export needs recurring events, which the standard library does not cover. The library
is maintained, has no dependencies of its own and is MIT-licensed.
```
