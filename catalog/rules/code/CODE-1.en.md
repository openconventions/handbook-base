+++
id = "CODE-1"
pack = "software"
level = "SHOULD"
core = true
applies_to = { kind = ["all"], visibility = ["all"] }
revision = 2
status = "active"
title = "One check gate"
short = "One command, `{{check_command}}`, runs every check that must pass; before a merge it runs in full on what lands."

[params.check_command]
description = "The command that runs a repository's whole check gate; a repository with another one names it in its repository.toml."
default = "scripts/check"
per_repository = true
+++

## Rule

Give the repository one command, `{{check_command}}`, that runs everything that must pass before
work counts as done, and name it in the README and in `AGENTS.md`. A repository whose gate has
another name, such as `npm run check`, sets `check_command` in its declaration; that is no
deviation. Checks that need running services or take very long, such as browser end-to-end tests,
may stand outside it when `AGENTS.md` says when they run.

Work counts as done only once the whole gate is green on it, whoever made it. Partial checks have
names of their own and are enough while working. Before a merge, the whole gate runs once on the
state that lands; an unchanged state needs no second run.

A check that did not run has not passed. Never weaken, skip or bypass a check to get a green result;
fix the cause, or change the check on purpose as a change of its own.

## Why

Neither a person nor an agent has to guess what must run before a merge. Counting only what really
ran prevents the most common false "done".

## Example

`{{check_command}}` runs formatting, linting, type checks, tests and the freshness of generated
files. A partial check is called `typecheck` or `test:e2e`, so the gate always means the whole.
