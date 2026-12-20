+++
id = "CODE-3"
revision = 1
title = "Linter, Formatter und gezielte Ausnahmen"
short = "Jede Sprache hat einen Formatter und einen strengen Linter im Prüftor; eine Lint-Ausnahme ist eng und begründet."
+++

## Rule

Gib jeder Sprache im Repository einen Formatter und einen Linter, streng eingestellt, und lass sie
im Prüftor laufen (CODE-1). Nutze die strengen Modi der Sprache, wo es sie gibt, etwa `strict` in
TypeScript oder `set -euo pipefail` in Shell-Skripten.

Eine Ausnahme von einer Lint-Regel nennt die eine Regel, die sie aufhebt, für den kleinsten
Bereich, der genügt (eine Zeile statt einer Datei, eine Datei statt des Repositorys), und steht mit
kurzer Begründung direkt daneben, im Code oder in der Konfiguration. Wo das Werkzeug es erlaubt,
ist die Begründung Teil der Ausnahme selbst; sonst steht sie in einem Kommentar in derselben Zeile
oder der darüber.

## Why

Linter fangen ganze Fehlerklassen ab, bevor jemand sie im Review suchen muss. Eine pauschale
Ausnahme schaltet auch die Regeln ab, an die niemand gedacht hat, und eine Ausnahme ohne Grund
lädt zur nächsten ein: KI-Agenten kopieren, was sie vorfinden. Eine Begründung in der Ausnahme
wandert mit, wenn der Code umzieht.

## Example

| Sprache | Basis der Referenz |
| --- | --- |
| Go | `gofmt`, `go vet`; Fehler mit Kontext verpackt |
| TypeScript | `strict`, kein `any`; ein Formatter und Linter, etwa Biome |
| Python | `ruff` für Lint und Format; Typannotationen |
| Rust | `rustfmt`, `clippy`; `#[expect(…, reason = "…")]` statt `#[allow]` |
| Shell | `set -euo pipefail`, `shellcheck` |
| Nix | `nixfmt` |

```ts
// eslint-disable-next-line no-console -- the CLI prints its result to stdout
console.log(report);
```
