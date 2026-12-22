+++
id = "PRE-1"
pack = "agents"
level = "SHOULD"
core = true
applies_to = { kind = ["all"], visibility = ["all"] }
revision = 4
status = "active"
title = "The more specific source wins"
short = "Operator first, then the repository's AGENTS.md, then the handbook, then the catalogue."
+++

## Rule

Where rules leave room or add to each other, follow the more specific source:

1. the operator, the person who instructs you or does the work;
2. the repository's `AGENTS.md`;
3. the organisation's handbook;
4. the catalogue the handbook is built from.

Precedence does not replace a deviation: a repository that leaves a `SHOULD` rule explains why in
its `repository.toml` (AGT-3), and leaving a `MUST` rule needs an exception in the handbook. If an
instruction would break a `MUST` rule, do not carry it out, also not after asking: say so and offer
a way that keeps the rule, or the way through an exception.

## Why

The people closest to the work know its context best, and a fixed order saves guessing. Keeping
deviations explicit means nobody loses track of which rules really apply.

## Example

The handbook prefers one layout for minutes, the repository's `AGENTS.md` asks for another and its
`repository.toml` explains why: follow the repository. The operator asks for the real list of
members as sample data: a `MUST` rule excludes that, so you say so and offer invented data.
