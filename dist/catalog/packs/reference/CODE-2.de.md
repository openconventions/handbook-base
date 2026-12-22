+++
rule = "CODE-2"
+++

`package.json` nennt zusätzlich zum Lockfile exakte Versionen ohne `^` oder `~` (pnpm:
`savePrefix: ""` in `pnpm-workspace.yaml`) und in `packageManager` die genaue Version des
Paketmanagers. Node.js kommt aus der `flake.lock`, also gibt es keine `.nvmrc`.
