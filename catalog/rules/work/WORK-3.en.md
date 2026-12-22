+++
id = "WORK-3"
pack = "core"
level = "SHOULD"
core = true
applies_to = { kind = ["all"], visibility = ["all"] }
revision = 2
status = "active"
title = "Check in proportion to the risk"
short = "Review the result of every run; get an independent review where a mistake costs data, access or operation."
+++

## Rule

- Something counts as done only once the repository's checks are green (see CODE-1).
- At the end of every run, review the change, with a review tool or by reading it.
- Changes to security, permissions, personal or stored data and their migrations, deployment,
  backups or recovery get an independent review, by an agent or person who did not write them,
  before they are taken over. Routine updates that the update service merges are covered by the
  gate. A local build proves neither the behaviour in production nor recovery.
- Start another round of review only if the previous one found real defects.
- Use subagents only for genuinely independent work or an independent review, not for every step.

## Why

Thoroughness shows in checking the right places, not all of them repeatedly. Whoever wrote a
change overlooks its gaps most easily, so a second look goes where a mistake costs data, access
or operation. Every extra round without a finding costs time and attention that is then missing
for the next real problem.

## Example

A fix to a typo on the website needs the checks and a look at the diff. A change to how the
member database stores addresses also gets a review by a second agent that did not write it, and
the hand-over says that the migration was tested on generated data only.
