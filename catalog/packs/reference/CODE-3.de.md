+++
rule = "CODE-3"
+++

| Sprache | Basis |
| --- | --- |
| Go | `gofmt`, `go vet`; Fehler mit Kontext verpackt |
| TypeScript | `strict`, kein `any`; genau ein Formatter und Linter je Repository |
| Python | `ruff` für Lint und Format; Typannotationen |
| Rust | `rustfmt`, `clippy` mit Warnungen als Fehler; kein `unwrap()` außerhalb von Tests und Programmstart |
| Shell | `set -euo pipefail`, `shellcheck`; die Git-Hooks des Kits sind POSIX-`sh` mit `set -eu`, damit sie überall laufen, wo Git läuft |
| Nix | `nixfmt` |

Die Begründung einer Lint-Ausnahme gehört zur Ausnahme selbst, wo das Werkzeug es kann:
`#[expect(<lint>, reason = "…")]` statt `#[allow]` in Rust, `-- <Grund>` hinter der Regel in ESLint
und oxlint, `// biome-ignore <regel>: <Grund>` in Biome, `# noqa: <Code>` mit dem Grund dahinter in
ruff.
