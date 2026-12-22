+++
rule = "AGT-3"
+++

Die `AGENTS.md` beginnt mit ihrem Titel. Der erste Absatz danach fordert auf, `.agents/handbook.md`
zu lesen, und darauf folgt die Zeile `@.agents/handbook.md` für sich allein: Mit ihr lädt Claude
Code den Kern von selbst, andere KI-Agenten folgen der Aufforderung im Text.

Jedes Repository hat außerdem diese Dateien, soweit die Organisation ihre Werkzeuge nutzt, die
meisten aus dem Kit (`handbook.py apply`): `CLAUDE.md` (AGT-1), `.claude/settings.json` (SEC-1),
`flake.nix`, `flake.lock` und `.envrc` (CODE-9), `vendir.yml` und `vendir.lock.yml` (CODE-8),
`renovate.json` (DEP-1) und `.github/workflows/check.yml` (CI-3).
