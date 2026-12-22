+++
id = "ENV-1"
pack = "ops"
level = "SHOULD"
applies_to = { kind = ["infra", "code"], visibility = ["all"] }
revision = 1
status = "active"
title = "Stages: local, production and staging `{{staging}}`"
short = "Services are checked locally and run in production; staging comes `{{staging}}`, and production runs only fixed states."

[params.staging]
description = "Whether every service has a staging stage before production."
default = "where-needed"
enum = ["where-needed", "always"]
order = ["where-needed", "always"]
+++

## Rule

For repositories that run or deploy a service:

| Stage | Where | For |
| --- | --- | --- |
| Local | own machine, tests in containers or virtual machines | develop and check |
| Staging | a server like production | try out, show, accept, rehearse updates and migrations |
| Production | the servers | real use |

A service has a staging stage `{{staging}}`:

- `where-needed`: only where it really needs one, such as for acceptance by others or for rehearsing
  migrations, and it may exist only for as long as it is needed;
- `always`: every service has one.

Where a service has staging, a change reaches production only after it ran there. Production runs
only a fixed, named state: a released version, or for a repository that is only deployed, a commit
of its main branch.

## Why

A stage costs maintenance, backups and attention, and one without users rarely finds anything that
tests and careful updates would not. Where people accept changes or data must survive a migration, a
rehearsal on staging is cheaper than a failure in production.

## Example

Example Co sets `staging = "always"`: its staging follows the main branch, and production gets only
tagged versions. A club with one website keeps `where-needed` and has no staging; it checks locally
and rolls out carefully.
