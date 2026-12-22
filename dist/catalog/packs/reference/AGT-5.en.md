+++
rule = "AGT-5"
+++

Claude Code reads the skills through the committed link `.claude/skills` to `{{skills_dir}}`, which
`handbook.py apply` creates, as it links every skill of the handbook release. Shared MCP servers
live in `.mcp.json` (Codex: `.codex/config.toml`), pinned to a version, and take secrets only from
environment variables.
