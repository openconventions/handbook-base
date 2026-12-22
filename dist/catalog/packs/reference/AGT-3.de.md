+++
rule = "AGT-3"
+++

Die `AGENTS.md` beginnt mit ihrem Titel. Der erste Absatz danach fordert auf, `.agents/handbook.md`
zu lesen, und darauf folgt die Zeile `@.agents/handbook.md` für sich allein: Mit ihr lädt Claude
Code den Kern von selbst, andere KI-Agenten folgen der Aufforderung im Text.

Jedes Repository hat außerdem diese Dateien, soweit die Organisation ihre Werkzeuge nutzt, die
meisten aus dem Kit (`handbook.py apply`):

- `CLAUDE.md` mit nur der Zeile `@AGENTS.md`; was nur Claude Code betrifft, liegt in `.claude/`
  (AGT-1), etwa `settings.json` mit den Sperren des Kits (SEC-1);
- `flake.nix` und `flake.lock` (CODE-9), `vendir.yml` und `vendir.lock.yml` (CODE-8);
- `renovate.json` (DEP-1) und einen Workflow für `renovate/**`, der das ganze Prüftor ausführt
  (CI-3), üblicherweise `.github/workflows/check.yml`.

Empfohlen sind eine `.editorconfig` und eine `.envrc` mit `use flake`.
