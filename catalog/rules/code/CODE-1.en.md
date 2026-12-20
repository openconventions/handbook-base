+++
id = "CODE-1"
pack = "software"
level = "SHOULD"
applies_to = { kind = ["all"], visibility = ["all"] }
revision = 1
status = "active"
extensible = true
title = "One check gate"
short = "One command, `{{check_command}}`, runs every check that must pass; before a merge it runs in full on what lands."

[params.check_command]
description = "The command that runs a repository's whole check gate."
default = "scripts/check"
+++

## Rule

Give the repository one command, `{{check_command}}`, that runs everything that must pass before
work counts as done, and name it in the README and in `AGENTS.md`. Checks that need running
services or take very long, such as tests in virtual machines or browser end-to-end tests, may
stand outside it when `AGENTS.md` says when they run.

Work counts as done only once the whole gate is green on it, whoever made it. Partial checks have
names of their own and are enough while working. Before a merge, the whole gate runs once on the
state that lands; a state that was checked and has not changed since needs
no second run. For merges by the update service, see CI-3.

A check that did not run has not passed. Never weaken, skip or bypass a check to get a green
result; fix the cause, or change the check on purpose as a change of its own.

## Why

One name for the same thing in every repository: neither a person nor an agent has to guess what
must run before a merge. Partial checks keep the work fast, and the whole gate at the end keeps
the main branch green. Counting only what really ran prevents the most common false "done".

## Example

`{{check_command}}` runs formatting, linting, type checks, tests and the freshness of generated
files (CODE-6). Partial checks such as `typecheck` or `test:e2e` are named differently, so the
gate always means the whole. The tests in virtual machines of `infra` stand outside it, and its
`AGENTS.md` says "before every change to a host module".
