+++
rule = "AGT-3"
+++

`AGENTS.md` starts with its title. The first paragraph after it asks the reader to read
`.agents/handbook.md`, and the line `@.agents/handbook.md` follows on its own: with it, Claude Code
loads the core by itself, and other agents follow the request in the text.

Every repository also has these files, as far as the organisation uses their tools, most of them
from the kit (`handbook.py apply`): `CLAUDE.md` (AGT-1), `.claude/settings.json` (SEC-1),
`flake.nix`, `flake.lock` and `.envrc` (CODE-9), `vendir.yml` and `vendir.lock.yml` (CODE-8),
`renovate.json` (DEP-1) and `.github/workflows/check.yml` (CI-3).
