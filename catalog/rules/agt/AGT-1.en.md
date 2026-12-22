+++
id = "AGT-1"
pack = "agents"
level = "SHOULD"
applies_to = { kind = ["all"], visibility = ["all"] }
revision = 1
status = "active"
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

An agent that looks for a file of its own name finds one there with a single line that imports
`AGENTS.md`. Its permissions live in its own folder.
