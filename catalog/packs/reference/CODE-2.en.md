+++
rule = "CODE-2"
+++

`package.json` names exact versions without `^` or `~`, besides the lockfile (pnpm: `savePrefix: ""`
in `pnpm-workspace.yaml`), and the exact version of the package manager in `packageManager`. Node.js
comes from `flake.lock`, so there is no `.nvmrc`.
