+++
rule = "CODE-3"
+++

| Language | Baseline |
| --- | --- |
| Go | `gofmt`, `go vet`; errors wrapped with context |
| TypeScript | `strict`, no `any`; exactly one formatter and linter per repository |
| Python | `ruff` for linting and formatting; type annotations |
| Rust | `rustfmt`, `clippy` with warnings as errors; no `unwrap()` outside tests and start-up |
| Shell | `set -euo pipefail`, `shellcheck`; the kit's Git hooks are POSIX `sh` with `set -eu`, so they run wherever Git runs |
| Nix | `nixfmt` |

The reason of a lint exception is part of it where the tool allows: `#[expect(<lint>, reason =
"…")]` instead of `#[allow]` in Rust, `-- <reason>` after the rule in ESLint and oxlint, `//
biome-ignore <rule>: <reason>` in Biome, `# noqa: <code>` followed by the reason in ruff.
