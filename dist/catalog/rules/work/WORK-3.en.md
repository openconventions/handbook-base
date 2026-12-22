+++
id = "WORK-3"
pack = "core"
level = "SHOULD"
core = true
applies_to = { kind = ["all"], visibility = ["all"] }
revision = 4
status = "active"
title = "Check in proportion to the risk"
short = "Review every run; independently where a mistake costs data, access, money or operation, and always for live systems."
+++

## Rule

- Something counts as done only once the repository's checks are green.
- At the end of every run, review the change, with a review tool or by reading it.
- Changes to security, permissions, money, personal or stored data and their migrations, deployment,
  backups or recovery get an independent review, by an agent or person who did not write them,
  before they are taken over. So does every change in a repository that steers live systems, such as
  a host configuration. Elsewhere, the check gate covers routine updates that an update service
  merges.
- A person stays responsible for what is taken over, also where an agent wrote or reviewed it:
  whoever gave the task, unless the organisation names someone else.
- A local build proves neither the behaviour in production nor recovery.
- Start another round of review only if the previous one found real defects.
- Use subagents only for genuinely independent work or an independent review, not for every step.

## Why

Whoever wrote a change overlooks its gaps most easily, so a second look goes where a mistake is
costly. Every extra round without a finding costs time and attention that is then missing for the
next real problem.

## Example

A corrected typo on the website needs the checks and a look at the change. A new fee in the
membership form is also read by someone who did not enter it, because every member pays what stands
there.
