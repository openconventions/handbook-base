+++
id = "DOC-4"
pack = "core"
level = "SHOULD"
applies_to = { kind = ["all"], visibility = ["all"] }
revision = 1
status = "active"
extensible = true
title = "Agent files are short and plain"
short = "Agent files are short and factual, without emphasis; what must always hold is enforced by a technical block."
+++

## Rule

Write agent files, such as `AGENTS.md`, the entry files of single agents and the organisation's
own files under `.agents/`, short and factual: plain sentences, one statement each, no emphasis
such as "IMPORTANT", words in capitals or piled-up bold. Typographic characters such as → · – ≥
are fine; emojis follow DOC-3.

What must hold without exception is secured by a technical block, such as a deny rule in the
agent's settings, a hook, a check or a missing permission, rather than by a sentence. The agent
file names the block in one line, so people and agents know it is there.

## Why

Piled-up emphasis does not make a model more obedient; it makes it apply rules too widely and
copy the tone into its own texts. A sentence can be overlooked or argued away, a block cannot.

## Example

Instead of "IMPORTANT: NEVER read .env files!!!", the agent's settings deny reading `.env` files
and keys, and `AGENTS.md` says: "The settings block reading `.env` files and keys (SEC-1)." In the
reference setup, that block is a deny rule in `.claude/settings.json`.
