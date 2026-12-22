+++
id = "CODE-3"
revision = 2
title = "Linter, Formatter und gezielte Ausnahmen"
short = "Jede Sprache hat einen Formatter und einen strengen Linter im Prüftor; eine Lint-Ausnahme ist eng und begründet."
+++

## Rule

Gib jeder Sprache im Repository einen Formatter und einen Linter, streng eingestellt, und lass sie
im Prüftor laufen (CODE-1). Nutze die strengen Modi der Sprache, wo es sie gibt, etwa `strict` in
TypeScript.

Eine Ausnahme von einer Lint-Regel nennt die eine Regel, die sie aufhebt, für den kleinsten Bereich,
der genügt (eine Zeile statt einer Datei, eine Datei statt des Repositorys), mit kurzer Begründung
direkt daneben, wo das Werkzeug es erlaubt als Teil der Ausnahme selbst. Eine Meldung, die eine
eigene Regel oder ein eigener Test des Repositorys ausgibt, nennt den Weg, die Ursache zu beheben,
nicht nur den Verstoß.

## Why

Linter fangen ganze Fehlerklassen ab, bevor jemand sie im Review suchen muss. Eine pauschale
Ausnahme schaltet auch die Regeln ab, an die niemand gedacht hat, und eine Ausnahme ohne Grund lädt
zur nächsten ein: KI-Agenten kopieren, was sie vorfinden.

## Example

```ts
// eslint-disable-next-line no-console -- the CLI prints its result to stdout
console.log(report);
```
