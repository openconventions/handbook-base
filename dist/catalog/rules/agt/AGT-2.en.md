+++
id = "AGT-2"
pack = "agents"
level = "SHOULD"
applies_to = { kind = ["all"], visibility = ["all"] }
revision = 1
status = "active"
title = "AGENTS.md stays short"
short = "AGENTS.md holds what is specific to the repository, in about {{agents_md_lines}} lines at most."

[params.agents_md_lines]
description = "Guideline for the length of a repository's AGENTS.md, in lines."
default = "80"
+++

## Rule

Keep `AGENTS.md` to about {{agents_md_lines}} lines at most. Write what is specific to the
repository and do not repeat the handbook; put procedures and rare details into skills, `.agents/`
or `docs/`, and link them.

A good order is: what the repository is, in two or three sentences; sources of truth (what lives
where, and what wins on conflict); commands; hard rules (what must never happen here); one line on
where deviations are recorded (AGT-3); further reading.

## Why

Agents load `AGENTS.md` and the handbook's core in full in every session. Every line costs attention
on every task, whether it fits or not, and together both should stay well below what a model still
follows reliably.
