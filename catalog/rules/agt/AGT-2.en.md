+++
id = "AGT-2"
pack = "core"
level = "SHOULD"
applies_to = { kind = ["all"], visibility = ["all"] }
revision = 1
status = "active"
extensible = true
title = "AGENTS.md stays short"
short = "AGENTS.md holds what is specific to the repository, in about {{agents_md_lines}} lines at most."

[params.agents_md_lines]
description = "Guideline for the length of a repository's AGENTS.md, in lines."
default = "80"
+++

## Rule

Keep `AGENTS.md` to about {{agents_md_lines}} lines at most. Write what is specific to the
repository and do not repeat the handbook; put procedures and rare details into skills,
`.agents/` or `docs/`, and link them. These sections are a good order:

| Section | Content |
| --- | --- |
| What this repository is | two or three sentences: purpose, main tools, state |
| Sources of truth | what lives where, and what wins on conflict |
| Commands | the check gate and what is needed every day |
| Hard rules | what must never happen in this repository |
| Deviations from the handbook | one item per rule, as AGT-3 describes |
| Further reading | links into `docs/` and `.agents/` |

## Why

Agents load `AGENTS.md` and the handbook's core in full in every session. Every line costs
attention on every task, whether it fits or not, and together both should stay well below what
a model still follows reliably; Claude Code, for example, advises under 200 lines for its memory
file, imports included.
