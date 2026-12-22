+++
rule = "AGT-3"
+++

`AGENTS.md` starts with its title. The first paragraph after it asks the reader to read
`.agents/handbook.md`, and the line `@.agents/handbook.md` follows on its own: with it, Claude Code
loads the core by itself, and other agents follow the request in the text.

Every repository also has these files, as far as the organisation uses their tools, most of them
from the kit (`handbook.py apply`):

- `CLAUDE.md` with only the line `@AGENTS.md`; what concerns only Claude Code lives in `.claude/`
  (AGT-1), such as `settings.json` with the kit's deny rules (SEC-1);
- `flake.nix` and `flake.lock` (CODE-9), `vendir.yml` and `vendir.lock.yml` (CODE-8);
- `renovate.json` (DEP-1) and a workflow for `renovate/**` that runs the whole gate (CI-3), by
  convention `.github/workflows/check.yml`.

An `.editorconfig` and an `.envrc` with `use flake` are recommended.
