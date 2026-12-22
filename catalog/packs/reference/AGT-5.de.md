+++
rule = "AGT-5"
+++

Claude Code liest die Skills über den committeten Link `.claude/skills` auf `{{skills_dir}}`, den
`handbook.py apply` anlegt, ebenso wie den Link zu jedem Skill des Handbuch-Releases. Gemeinsame
MCP-Server stehen in `.mcp.json` (Codex: `.codex/config.toml`), auf eine Version festgelegt, und
bekommen Secrets nur aus Umgebungsvariablen.
