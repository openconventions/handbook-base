+++
id = "CODE-3"
pack = "software"
level = "SHOULD"
applies_to = { kind = ["all"], visibility = ["all"] }
revision = 1
status = "active"
extensible = true
title = "Linters, formatters and narrow exceptions"
short = "Every language has one formatter and a strict linter in the gate; a lint exception is narrow and gives its reason."
+++

## Rule

Give every language in the repository one formatter and one linter, at a strict setting, and run
them in the check gate (CODE-1). Use the language's strict modes where it has them, such as
`strict` in TypeScript or `set -euo pipefail` in shell scripts.

An exception to a lint rule names the one rule it lifts, for the smallest scope that works (a
line rather than a file, a file rather than the repository), and carries a short reason right
next to it, inline in the code or in the configuration. Where the tool allows it, the reason is
part of the suppression itself; otherwise it stands in a comment on the same line or the one
above.

## Why

Linters catch whole classes of defects before anyone has to look for them in review. A blanket
exception also switches off the rules nobody thought of, and an exception without a reason
invites the next one: agents copy what they find. A reason inside the suppression travels with
it when the code moves.

## Example

| Language | Reference baseline |
| --- | --- |
| Go | `gofmt`, `go vet`; errors wrapped with context |
| TypeScript | `strict`, no `any`; one formatter and linter, such as Biome |
| Python | `ruff` for linting and formatting; type annotations |
| Rust | `rustfmt`, `clippy`; `#[expect(…, reason = "…")]` instead of `#[allow]` |
| Shell | `set -euo pipefail`, `shellcheck` |
| Nix | `nixfmt` |

```ts
// eslint-disable-next-line no-console -- the CLI prints its result to stdout
console.log(report);
```
