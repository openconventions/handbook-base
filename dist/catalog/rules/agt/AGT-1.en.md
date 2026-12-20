+++
id = "AGT-1"
pack = "core"
level = "SHOULD"
applies_to = { kind = ["all"], visibility = ["all"] }
revision = 1
status = "active"
extensible = true
title = "One entry file for every agent"
short = "Every repository has an AGENTS.md; files that one tool reads only import it and add that tool's notes."
+++

## Rule

Keep the instructions for agents in one file, `AGENTS.md` at the root of the repository, in the
open [AGENTS.md](https://agents.md) format. A tool that reads a file of its own name gets one that
imports or points to `AGENTS.md` and adds at most notes that concern only that tool. Settings for
one tool live in that tool's folder; configuration that all agents share, such as MCP servers, is
described in `AGENTS.md`.

## Why

Tools read different file names. With one text, every agent and every person reads the same
rules, while two versions drift apart.

## Example

In the reference setup, `CLAUDE.md` contains the line `@AGENTS.md`, which makes Claude Code read
the same file as Codex and other tools. Claude Code's permissions live in
`.claude/settings.json`, and `AGENTS.md` names the MCP servers of `.mcp.json`.
