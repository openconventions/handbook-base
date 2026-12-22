+++
id = "PRE-1"
pack = "core"
level = "SHOULD"
core = true
applies_to = { kind = ["all"], visibility = ["all"] }
revision = 3
status = "active"
title = "The more specific source wins"
short = "Operator first, then the repository's AGENTS.md, then the handbook, then the catalogue."
+++

## Rule

When rules leave room for interpretation or add to each other, follow the more specific source:

1. the operator, the person who instructs you or does the work;
2. the repository's `AGENTS.md`;
3. the organisation's handbook;
4. the catalogue the handbook is built from.

Precedence does not replace a deviation: a repository that leaves a `SHOULD` rule records why as
an explanation in its `repository.toml` (see AGT-3), and one that leaves a `MUST` rule needs an
exception in the handbook. If an
instruction would break a `MUST` rule, say so and ask before you act.

## Why

The people closest to the work know its context best, and a fixed order saves guessing. Keeping
deviations explicit means nobody loses track of which rules really apply.

## Example

The handbook prefers one layout for minutes, the repository's `AGENTS.md` asks for another and its
`repository.toml` explains the rule: follow the repository. The operator asks you to add the real
list of members, or a real customer export, as sample data: a `MUST` rule excludes that, so you say
so, ask, and offer invented sample data or the way through an exception.
